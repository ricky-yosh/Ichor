// Standalone Linux research proxy. Fork before starting editor threads.
#include "trace.hpp"
#include <atomic>
#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <pthread.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <thread>
#include <unistd.h>

using Tick=int64_t;
struct Counts { Tick calls=0, bytes=0; };
#ifdef CENSUS
thread_local Counts* active=nullptr;
void arm(Counts* c) { active=c; }
void* operator new(size_t n) {
    if (active) { ++active->calls; active->bytes+=n; }
    if (void* p=std::malloc(n?n:1)) return p;
    throw std::bad_alloc();
}
void* operator new[](size_t n) { return ::operator new(n); }
void operator delete(void* p) noexcept { std::free(p); }
void operator delete[](void* p) noexcept { std::free(p); }
void operator delete(void* p,size_t) noexcept { std::free(p); }
void operator delete[](void* p,size_t) noexcept { std::free(p); }
#else
void arm(Counts*) {}
#endif

void pin(int cpu) {
    check(cpu>=0 && cpu<CPU_SETSIZE);
    cpu_set_t cpus;
    CPU_ZERO(&cpus); CPU_SET(cpu,&cpus);
    check(!pthread_setaffinity_np(pthread_self(),sizeof cpus,&cpus));
}
Tick now(clockid_t c=CLOCK_MONOTONIC) {
    timespec t;
    check(!clock_gettime(c,&t));
    return t.tv_sec*second+t.tv_nsec;
}
void until(Tick target) {
    timespec t{target/second,target%second};
    int err=0;
    do { err=clock_nanosleep(CLOCK_MONOTONIC,TIMER_ABSTIME,&t,nullptr); } while (err==EINTR);
    check(!err);
}
void write_all(int fd,const void* src,size_t size) {
    auto ptr=static_cast<const uint8_t*>(src);
    while (size) {
        auto written=send(fd,ptr,size,MSG_NOSIGNAL);
        if (written<0 && errno==EINTR) continue;
        check(written>0);
        ptr+=written; size-=written;
    }
}
void read_all(int fd,void* dest,size_t size) {
    auto ptr=static_cast<uint8_t*>(dest);
    while (size) {
        auto got=recv(fd,ptr,size,0);
        if (got<0 && errno==EINTR) continue;
        check(got>0);
        ptr+=got; size-=got;
    }
}
struct Channel {
    int fd;
    size_t bytes=0,sent=0;
    void send_frame(uint8_t lane,const void* buf,size_t n) {
        check(n && n<=max_frame);
        uint8_t h[]={lane,uint8_t(n>>24),uint8_t(n>>16),uint8_t(n>>8),uint8_t(n)};
        write_all(fd,h,sizeof h);
        write_all(fd,buf,n);
        sent+=sizeof h+n;
    }
    void json(const J& obj) {
        auto body=obj.dump();
        send_frame(0,body.data(),body.size());
    }
    Bytes receive(uint8_t lane) {
        uint8_t h[5];
        read_all(fd,h,sizeof h);
        check(h[0]==lane);
        auto n=uint32_t(h[1])<<24|uint32_t(h[2])<<16|uint32_t(h[3])<<8|h[4];
        check(n && n<=max_frame);
        bytes+=5+n;
        Bytes b(n);
        read_all(fd,b.data(),b.size());
        return b;
    }
    J json() { return J::parse(receive(0)); }
};

struct Sent {
    Tick start=0,request=0,body=0,encode_cpu=0,reply_bytes=0;
    Counts heap;
};
void backend(int fd,const vector<Step>& steps,Format mode,int cpu) {
    pin(cpu);
    Channel c{fd};
    vector<Sent> samples(steps.size());
    int tx=0,obs=100;
    for (size_t i=0;i<steps.size();++i) {
        const auto& s=steps[i];
        auto& out=samples[i];
        c.sent=0;
        if (s.k==1) { tx=0; obs=100; }
        if (!s.request()) until(s.due);
        arm(&out.heap);
        if (s.request()) {
            c.bytes=0;
            check(c.json()==s.request_json());
            out.request=c.bytes;
        }
        out.start=now();
        check(obs+1==100+s.k && tx+s.edit()==s.tx());
        if (s.request()) c.json(s.reply());
        if (s.edit() && s.work!=snapshot) { ++tx; c.json(s.fact()); }
        c.json(s.envelope());
        auto b=capture(s);
        auto start=now(CLOCK_THREAD_CPUTIME_ID);
        auto body=encode(b,mode);
        out.encode_cpu=now(CLOCK_THREAD_CPUTIME_ID)-start;
        out.body=body.size();
        c.send_frame(1,body.data(),body.size());
        // A later fact must be caught up before this replacement becomes live.
        if (s.work==snapshot) { ++tx; c.json(s.fact()); }
        out.reply_bytes=c.sent;
        ++obs;
        arm(nullptr);
    }
    // Measurement records follow the complete replay. Never read as application data.
    write_all(fd,samples.data(),samples.size()*sizeof(Sent));
}

struct Timing {
    Tick issued=0,ack=0,decode_cpu=0,ready=0,picked=0,wait=0,bytes=0,request_bytes=0;
    Counts client,worker;
    int depth=0;
};
struct View {
    vector<Pose> poses=vector<Pose>(crowd);
    size_t size=0;
    int obs=0,tx=0,marker=0;
};
struct Inbox {
    static constexpr size_t capacity=8;
    std::array<View,capacity> slots;
    std::atomic<size_t> produced=0,consumed=0;
};
void receiver(int fd,const vector<Step>& steps,Format mode,int cpu,Inbox& box,
              vector<Timing>& log,vector<Sent>& sent) {
    pin(cpu);
    Channel c{fd};
    std::array<Model,4> models{Model(sparse),Model(burst),Model(snapshot),Model(dense)};
    for (size_t i=0;i<steps.size();++i) {
        auto& s=steps[i];
        auto& t=log[i];
        auto& model=models[s.work];
        c.bytes=0;
        arm(&t.worker);
        if (s.request()) {
            check(c.json()==s.reply());
            t.ack=now();
        }
        if (s.edit() && s.work!=snapshot) model.commit(s,c.json());
        check(c.json()==s.envelope());
        auto bytes=c.receive(1);
        auto before=now(CLOCK_THREAD_CPUTIME_ID);
        auto b=decode(bytes,mode,s.n(),s.values());
        t.decode_cpu=now(CLOCK_THREAD_CPUTIME_ID)-before;
        model.apply(s,b);
        if (s.work==snapshot) model.commit(s,c.json());
        model.verify(s);
        t.bytes=c.bytes;
        if (i-box.consumed.load(std::memory_order_acquire)>=box.capacity) {
            auto start=now();
            while (i-box.consumed.load(std::memory_order_acquire)>=box.capacity)
                std::this_thread::yield();
            t.wait=now()-start;
        }
        // No UI allocation, lock, deserialization or reclamation.
        auto& v=box.slots[i%box.capacity];
        v.size=model.world.size();
        std::copy(model.world.begin(),model.world.end(),v.poses.begin());
        v.tx=model.history.back().tx;
        v.obs=model.obs; v.marker=model.marker;
        t.depth=int(1+i-box.consumed.load(std::memory_order_acquire));
        arm(nullptr);
        t.ready=now();
        box.produced.store(i+1,std::memory_order_release);
    }
    read_all(fd,sent.data(),sent.size()*sizeof(Sent));
}

struct Frame {
    Tick due,start,handoff,end;
    size_t picked;
    Counts heap;
};
void screen(const vector<Step>& steps,Inbox& box,vector<Timing>& log,
            vector<Frame>& frames,Tick origin,int cpu) {
    pin(cpu);
    size_t consumed=0;
    // The polling thread never waits for a producer. Include empty polls.
    for (Tick k=0;consumed<steps.size();++k) {
        Tick due=origin+k*second/60;
        until(due);
        Tick start=now();
        check(start-origin<120*second);
        Counts heap;
        arm(&heap);
        size_t top=box.produced.load(std::memory_order_acquire);
#ifdef STALL_CHECK
        // Positive timing control only. Delay the first measured sparse handoff.
        if (consumed<=size_t(warmups[sparse]) && top>size_t(warmups[sparse]))
            until(start+22'000'000);
#endif
        for (size_t i=consumed;i<top;++i) {
            auto& s=steps[i];
            auto& v=box.slots[i%box.capacity];
            check(v.obs==100+s.k && v.tx==80+s.tx() && v.marker==s.value(s.tx()));
            check(v.size==size_t(s.entities()) && v.poses[edited]==pose(s.work,edited,s.k));
            log[i].picked=now();
        }
        box.consumed.store(top,std::memory_order_release);
        auto handoff=now();
        Tick stop=now(CLOCK_THREAD_CPUTIME_ID)+3'000'000;
        do {
            for (int i=0;i<512;++i) std::atomic_signal_fence(std::memory_order_seq_cst);
        } while (now(CLOCK_THREAD_CPUTIME_ID)<stop);
        arm(nullptr);
        frames.push_back({due,start,handoff,now(),top-consumed,heap});
        consumed=top;
    }
}

int main(int argc,char** argv) {
    check(argc==7);
    int index=std::find(modes.begin(),modes.end(),string(argv[1]))-modes.begin();
    check(index<int(modes.size()));
    auto mode=Format(index);
    int fd[2];
    check(!socketpair(AF_UNIX,SOCK_STREAM,0,fd));
    // All processes and threads use the same Linux monotonic timebase.
    Tick origin=now()+100'000'000;
    auto phase=std::stoll(argv[6]);
    check(phase>=0 && phase<second/60);
    auto steps=script(origin+second/2+phase);
    pid_t child=fork();
    check(child>=0);
    if (child==0) {
        close(fd[0]);
        backend(fd[1],steps,mode,std::stoi(argv[2]));
        close(fd[1]);
        _exit(0);
    }
    close(fd[1]);
    Inbox box;
    vector<Timing> log(steps.size());
    vector<Sent> sent(steps.size());
    vector<Frame> frames;
    frames.reserve(8192);
    std::thread worker([&] {
        receiver(fd[0],steps,mode,std::stoi(argv[3]),box,log,sent);
    });
    std::thread source([&] {
        pin(std::stoi(argv[5]));
        Channel c{fd[0]};
        for (size_t i=0;i<steps.size();++i) {
            auto& s=steps[i];
            if (!s.request()) continue;
            until(s.due);
            auto& t=log[i];
            c.sent=0;
            t.issued=now();
            arm(&t.client);
            c.json(s.request_json());
            t.request_bytes=c.sent;
            arm(nullptr);
        }
    });
    screen(steps,box,log,frames,origin,std::stoi(argv[4]));
    source.join(); worker.join();
    close(fd[0]);
    int status=0;
    check(waitpid(child,&status,0)==child && WIFEXITED(status) && WEXITSTATUS(status)==0);
    for (size_t i=0;i<steps.size();++i) {
        auto& s=steps[i];
        if (!s.measured()) continue;
        auto& m=sent[i];
        auto& t=log[i];
        auto issued=s.request()?t.issued:m.start;
        check(t.bytes==m.reply_bytes && t.request_bytes==m.request);
        check(s.due<=issued && issued<=m.start && m.start<=t.ready && t.ready<=t.picked);
        auto calls=m.heap.calls+t.worker.calls+t.client.calls;
        auto bytes=m.heap.bytes+t.worker.bytes+t.client.bytes;
        std::printf("update,%s,%d",names[s.work],s.k);
        for (Tick x:{t.bytes+m.request,m.body,issued-s.due,m.start-s.due,m.encode_cpu,t.decode_cpu,
                     t.ack?t.ack-s.due:0,t.ready-s.due,t.picked-s.due,t.wait,Tick(t.depth),
                     t.ready-m.start,
                     calls,bytes,m.heap.calls,m.heap.bytes,t.worker.calls,t.worker.bytes})
            std::printf(",%ld",long(x));
        std::puts("");
    }
    size_t cursor=0;
    for (auto& f:frames) {
        while (cursor<steps.size() && steps[cursor].due<=f.due) ++cursor;
        if (cursor && !steps[cursor-1].measured()) continue;
        auto name=cursor?names[steps[cursor-1].work]:"idle";
        std::printf("frame,%s,%ld,%ld,%ld,%ld,%zu,%ld,%ld\n",name,long(f.due-origin),
                    long(f.start-f.due),long(f.handoff-f.start),long(f.end-f.start),
                    f.picked,long(f.heap.calls),long(f.heap.bytes));
    }
}
