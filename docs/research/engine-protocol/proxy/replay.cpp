// Research proxy only. No Ichor code or bindings. See ../method.md.
#include "json.hpp"
#include <array>
#include <atomic>
#include <cstdint>
#include <vector>
#include <pthread.h>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <semaphore>
#include <string>
#include <thread>
#include <sys/socket.h>
#include <sys/uio.h>
#include <unistd.h>

using J = nlohmann::json;
using Bytes = std::vector<uint8_t>;
using namespace std::chrono;
using Clock = steady_clock;
using std::string;
using std::to_string;
using std::vector;
constexpr int entities = 128, samples = 4, scene = 4096;

// Only armed during the separate codec census. Count requested bytes, not RSS.
struct Counters { long calls = 0, bytes = 0; };
thread_local Counters* census = nullptr;
void* operator new(size_t n) {
    if (census) { ++census->calls; census->bytes += n; }
    if (void* p = std::malloc(n ? n : 1)) return p;
    throw std::bad_alloc();
}
void* operator new[](size_t n) { return ::operator new(n); }
void operator delete(void* p) noexcept { std::free(p); }
void operator delete[](void* p) noexcept { std::free(p); }
void operator delete(void* p, size_t) noexcept { std::free(p); }
void operator delete[](void* p, size_t) noexcept { std::free(p); }
void require(bool ok) { if (!ok) std::abort(); }
int64_t cpu() {
    timespec t;
    require(!clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t));
    return t.tv_sec * 1000000000LL + t.tv_nsec;
}
double since(Clock::time_point start) {
    return duration<double, std::micro>(Clock::now()-start).count();
}

// All maps use the same text keys. Only the codec of the selected lane varies.
enum Lane : uint8_t { control = 0, bulk = 1 };
struct Msg { Lane lane; J tree; };
struct Turn { vector<Msg> requests, responses; };
using Trace = vector<Turn>;
struct Format {
    string name;
    bool cbor(Lane lane) const {
        return name == "cbor" || (name == "split" && lane == bulk);
    }
};
struct Body {
    string text;
    Bytes bytes;
    const void* data() const { return text.empty() ? (const void*)bytes.data() : text.data(); }
    size_t size() const { return text.size() + bytes.size(); }
};
Body encode(const Msg& m, const Format& fmt) {
    if (fmt.cbor(m.lane)) return {{}, J::to_cbor(m.tree)};
    return {m.tree.dump(), {}};
}
J decode(bool binary, const void* data, size_t n) {
    auto p = static_cast<const uint8_t*>(data);
    return binary ? J::from_cbor(p,p+n) : J::parse(p,p+n);
}
void send_msg(int fd, const Msg& m, const Format& fmt) {
    auto b = encode(m,fmt);
    require(b.size() > 0 && b.size() <= 16*1024*1024);
    const uint32_t n = b.size();
    uint8_t h[]{m.lane,uint8_t(n>>24),uint8_t(n>>16),uint8_t(n>>8),uint8_t(n)};
    iovec v[]{{h,sizeof h},{const_cast<void*>(b.data()),n}};
    for (int i=0; i<2;) {
        ssize_t sent = writev(fd,v+i,2-i);
        require(sent>0);
        size_t left=sent;
        while (i<2 && left>=v[i].iov_len) left -= v[i++].iov_len;
        if (left) {
            v[i].iov_base=static_cast<uint8_t*>(v[i].iov_base)+left;
            v[i].iov_len-=left;
        }
    }
}
J receive(int fd, const Msg& expected, const Format& fmt) {
    uint8_t h[5];
    require(recv(fd,h,5,MSG_WAITALL)==5 && h[0]==expected.lane);
    uint32_t n=(uint32_t(h[1])<<24)|(uint32_t(h[2])<<16)|(uint32_t(h[3])<<8)|h[4];
    require(n>0 && n<=16*1024*1024);
    Bytes bytes(n);
    require(recv(fd,bytes.data(),n,MSG_WAITALL)==n);
    auto j=decode(fmt.cbor(expected.lane),bytes.data(),n);
    require(j==expected.tree); // positive trace oracle, shared by both codecs
    return j;
}

J target(int revision, bool project=false) {
    if (project) return {{"kind","project"},{"id","p1"},{"revision",revision}};
    return {{"kind","world"},{"id","w4"},{"revision",revision},
            {"session_incarnation","s9"},{"world_incarnation","w4"}};
}
J projection() {
    return {{"id","inspect/v3"},{"authorization","scope-1"},{"authorization_epoch","a2"}};
}
J cursor(int seq) { return {{"generation","g7"},{"sequence",seq}}; }
J marks(int tx,int obs) {
    return {{"transaction",cursor(tx)},{"observation",cursor(obs)},{"lifecycle",cursor(7)}};
}
J request(int id,string method,J params) {
    return {{"jsonrpc","2.0"},{"method",method},{"id",id},{"params",std::move(params)}};
}
J reply(int id,J body) { return {{"jsonrpc","2.0"},{"id",id},{"result",std::move(body)}}; }
J notify(J body,string method="stream.event") {
    return {{"jsonrpc","2.0"},{"method",method},{"params",std::move(body)}};
}
J event(int seq,int revision,bool project,bool visual) {
    auto stream=cursor(seq);
    stream["kind"]=visual?"observation":"transaction";
    return {{"schema","ichor.event/1"},{"event_id",(visual?"obs-":"tx-")+to_string(seq)},
            {"kind",visual?"observation.changed":"state.changed"},{"stream",stream},
            {"target",target(revision,project)},{"projection",projection()},
            {"delivery",{{"loss_policy",visual?"latest":"retain"},{"mode","exact"},
                         {"coalescing_key",visual?J("inspected-poses"):J(nullptr)}}}};
}
Msg commit_event(int seq,int revision,int value,bool project,string op) {
    auto e=event(seq,revision,project,false);
    e["transaction_id"]="tx-"+to_string(seq);
    e["trace_id"]="trace-"+to_string(seq);
    e["origin"]={{"client","cli-2"},{"operation",op}};
    e["changes"]=J::array({{{"object_id",project?"root":"live:w4:e0:g2"},
                            {"path",project?"transform.angle":"inspector.marker"},
                            {"kind","set"},{"value",value}}});
    return {control,notify(std::move(e))};
}
Trace sparse() {
    Trace turns;
    for (int i=1;i<=3;++i) {
        string op=i==1?"edit.apply":i==2?"edit.undo":"edit.redo";
        J args={{"target",target(40+i-1,true)},{"expected_revision",40+i-1},
                {"idempotency_key","cmd-"+to_string(i)},{"catalog","catalog-4"}};
        if (i==1) args["changes"]=J::array({{{"object_id","root"},{"path","transform.angle"},
                                             {"kind","set"},{"value",90}}});
        J result={{"transaction_id","tx-"+to_string(80+i)},{"revision",40+i},
                  {"changed",J::array({{{"object_id","root"},{"path","transform.angle"},
                                        {"version",40+i}}})},{"cursor",cursor(80+i)}};
        turns.push_back({{{control,request(i,op,args)}},
                         {{control,reply(i,result)},commit_event(80+i,40+i,i==2?0:90,true,op)}});
    }
    return turns;
}

using Pose = std::array<double,10>;
constexpr std::array fields{"x","y","z","qx","qy","qz","qw","sx","sy","sz"};
Pose pose(int i,int tick) {
    // X changes at samples 1 and 3, Y at 2 and 4. Losing the older X is observable.
    return {(i*31-512+(tick+1)/2)*0.0137, (i*11+tick/2)*0.03125, (i%13)*0.3,
            0.0,0.0,0.0,1.0,1.0,1.0,1.0};
}
J row(int i,int base,int tick) {
    const auto v=pose(i,tick), old=pose(i,base);
    J values=J::object();
    for (int k=0;k<10;++k) if (base<0 || old[k]!=v[k]) values[fields[k]]=v[k];
    return {{"id","live:w4:e"+to_string(i)+":g2"},{"values",std::move(values)}};
}
Trace burst(bool fragmented,bool delta,bool latest) {
    Turn t;
    t.responses.push_back(commit_event(81,41,1,false,"edit.apply"));
    for (int k=latest?samples:1;k<=samples;++k) {
        int base=latest?0:k-1;
        J e=event(100+k,41,false,true);
        e["observation"]={{"epoch","e4"},{"sequence",100+k},{"tick",500+k},
                          {"phase","post_step"},{"safe_point_id","sp-"+to_string(k)}};
        auto& policy=e["delivery"];
        policy["reducer"]="last_absolute_pose";
        if (latest) {
            policy["mode"]="summary";
            policy["covered_range"]={{"first_sequence",101},{"last_sequence",100+k},{"count",k}};
        }
        e["base"]=100+base;
        const int parts=fragmented?entities:1;
        for (int part=0;part<parts;++part) {
            J rows=J::array();
            for (int i=part*entities/parts;i<(part+1)*entities/parts;++i)
                rows.push_back(row(i,delta?base:-1,k));
            // Parts stage one logical event. Only the last part advances its cursor.
            e["part"]=part;
            e["parts"]=parts;
            e["changes"]=std::move(rows);
            t.responses.push_back({bulk,notify(e)});
        }
    }
    return {std::move(t)};
}
Trace reconnect(bool expired) {
    J start={{"target",target(40)},{"projection",projection()},{"cursors",marks(80,100)}};
    Msg resume{control,request(1,"session.resume",start)};
    Msg next=commit_event(82,42,2,false,"edit.apply");
    if (!expired) {
        return {{{resume},{{control,reply(1,{{"status","retained"}})},
                            commit_event(81,41,1,false,"edit.apply"),next}}};
    }
    J err={{"jsonrpc","2.0"},{"id",1},{"error",{{"code",-32001},{"message","Cursor expired"},
             {"data",{{"code","cursor.expired"},{"stream","transaction"}}}}}};
    J rows=J::array();
    for (int i=0;i<scene;++i) rows.push_back(row(i,-1,0));
    J receipt={{"transfer","r-7"},{"schema","view/1"},{"resume_token","rt-1"},
               {"target",target(41)},{"projection",projection()},{"watermarks",marks(81,100)}};
    J body=receipt;
    body["poses"]=std::move(rows);
    body["marker"]=1;
    return {{{resume},{{control,err}}},
            {{{control,request(2,"session.snapshot",start)}},
             {{control,reply(2,receipt)},{bulk,notify(std::move(body),"snapshot.data")},next}}};
}

// A small positive-path projection. Each exchange starts from the same frozen baseline.
struct View {
    int tx=80,revision=40,obs=100,marker=0,part=0;
    vector<Pose> poses;
    explicit View(int n) : poses(n) {
        for (int i=0;i<n;++i) poses[i]=pose(i,0);
    }
    void rows(const J& changes,vector<Pose>& out,int first) {
        for (const auto& r:changes) {
            auto& v=out.at(first++);
            for (int a=0;a<10;++a) {
                const auto& values=r.at("values");
                if (auto it=values.find(fields[a]); it!=values.end()) v[a]=it->get<double>();
            }
        }
    }
    void reduce(const J& m) {
        if (!m.contains("method")) return; // receipts and errors were checked on receipt
        const auto& p=m.at("params");
        if (m.at("method")=="snapshot.data") {
            vector<Pose> staged(scene);
            rows(p.at("poses"),staged,0);
            require(p.at("watermarks")==marks(81,100) && p.at("target")==target(41));
            poses.swap(staged);
            tx=81; revision=41; marker=p.at("marker");
        } else if (p.at("kind")=="state.changed") {
            require(p.at("stream").at("sequence")==tx+1 && p.at("target").at("revision")==revision+1);
            marker=p.at("changes").at(0).at("value");
            require(p.at("transaction_id")=="tx-"+to_string(tx+1));
            ++tx; ++revision;
        } else {
            require(p.at("base")==obs && p.at("target").at("revision")==revision);
            int seq=p.at("stream").at("sequence"), parts=p.at("parts");
            require(p.at("part")==part);
            const auto& delivery=p.at("delivery");
            if (delivery.at("mode")=="summary") {
                auto& r=delivery.at("covered_range");
                require(r.at("first_sequence")==obs+1 && r.at("last_sequence")==seq &&
                        r.at("count")==seq-obs && seq>obs);
            } else require(seq==obs+1);
            rows(p.at("changes"),poses,part*entities/parts);
            if (++part==parts) { part=0; obs=seq; }
        }
    }
};

void pin(int id) {
    cpu_set_t set;
    CPU_ZERO(&set);
    CPU_SET(id,&set);
    require(!pthread_setaffinity_np(pthread_self(),sizeof(set),&set));
}
void check_types(const Format& fmt) {
    J test={{"max",9007199254740991LL},{"min",-9007199254740991LL},
            {"flags",J::array({true,false,nullptr})},{"name","Ω\n☃"},
            {"id","18446744073709551615"},{"n",0.1}};
    for (Lane lane:{control,bulk}) {
        Body b=encode({lane,test},fmt);
        require(decode(fmt.cbor(lane),b.data(),b.size())==test);
    }
}
void measure(const char* unit,const Trace& trace,const Format& fmt,int repeat) {
    vector<const Msg*> input;
    vector<Body> wire;
    size_t bytes=0,largest=0;
    for (auto& t:trace) for (auto* channel:{&t.requests,&t.responses})
        for (auto& m:*channel) {
            input.push_back(&m);
            auto& b=wire.emplace_back(encode(m,fmt));
            bytes+=5+b.size();
            largest=std::max(largest,5+b.size());
            require(decode(fmt.cbor(m.lane),b.data(),b.size())==m.tree);
        }
    auto run=[&](bool encoding) {
        for (size_t i=0;i<input.size();++i) {
            const auto& m=*input[i]; auto& b=wire[i];
            if (encoding) require(encode(m,fmt).size()==b.size());
            else require(decode(fmt.cbor(m.lane),b.data(),b.size()).size()==m.tree.size());
        }
    };
    Counters e,d;
    for (bool encoding:{true,false}) {
        census=encoding?&e:&d;
        run(encoding);
        census=nullptr;
    }
    std::printf("wire,%s,%zu,%zu,%zu,%ld,%ld,%ld,%ld\n",unit,input.size(),bytes,
                largest,e.calls,e.bytes,d.calls,d.bytes);
    for (int iteration=-2;iteration<repeat;++iteration) {
        auto a=cpu(); run(true);
        auto b=cpu(); run(false);
        auto c=cpu();
        if (iteration>=0) std::printf("cpu,%s,%.3f,%.3f\n",unit,(b-a)/1e3,(c-b)/1e3);
    }
}

#ifndef CHECK_BACKLOG
int main(int argc,char** argv) {
    require(argc==7); // case, format, exchanges, CPU iterations, client CPU, server CPU
    string shape=argv[1];
    Format fmt{argv[2]};
    const int rounds=std::stoi(argv[3]), repeat=std::stoi(argv[4]);
    require(rounds>0 && repeat>0 && (fmt.name=="json" || fmt.name=="cbor" || fmt.name=="split"));
    pin(std::stoi(argv[5]));
    check_types(fmt);
    const bool idle=shape=="idle", edit=shape=="sparse";
    const bool recovery=shape=="resume" || shape=="snapshot";
    Trace trace;
    if (edit) trace=sparse();
    else if (recovery) trace=reconnect(shape=="snapshot");
    else if (!idle) {
        require(shape=="parts" || shape=="batch" || shape=="delta" ||
                shape=="latest" || shape=="folded");
        trace=burst(shape=="parts",shape=="delta" || shape=="folded",
                    shape=="latest" || shape=="folded");
    }
    const char* ops[]={"apply","undo","redo"};
    if (edit) for (int i=0;i<3;++i) measure(ops[i],{trace[i]},fmt,repeat);
    else measure(shape.c_str(),trace,fmt,repeat);
    int fd[2];
    require(!socketpair(AF_UNIX,SOCK_STREAM,0,fd));
    constexpr int warm=3;
    std::binary_semaphore ready(0),release(0);
    std::thread server([&] {
        pin(std::stoi(argv[6]));
        ready.release();
        for (int i=-warm;i<rounds;++i) {
            for (auto& t:trace) {
                if (t.requests.empty()) release.acquire();
                for (auto& m:t.requests) receive(fd[1],m,fmt);
                for (auto& m:t.responses) send_msg(fd[1],m,fmt);
            }
        }
    });
    ready.acquire();
    Clock::time_point next=Clock::now();
    for (int i=-warm;i<rounds;++i) {
        View view(recovery?scene:edit||idle?0:entities);
        if (shape=="snapshot") view.poses.clear(); // no reusable base
        for (int op=0;op<(edit?3:1);++op) {
            std::this_thread::sleep_until(next);
            auto start=Clock::now();
            next=start+(edit?nanoseconds(100000000):nanoseconds(16666667));
            double ack=0;
            for (int j=edit?op:0;j<(edit?op+1:int(trace.size()));++j) {
                auto& t=trace[j];
                if (t.requests.empty()) release.release();
                for (auto& m:t.requests) send_msg(fd[0],m,fmt);
                for (auto& m:t.responses) {
                    J obj=receive(fd[0],m,fmt);
                    if (edit && obj.contains("result")) ack=since(start);
                    view.reduce(obj);
                }
            }
            double elapsed=since(start);
            // Synthetic foreground work, identical for all arms including idle.
            int64_t until=cpu()+3000000;
            do { for(int k=0;k<512;++k) std::atomic_signal_fence(std::memory_order_seq_cst); }
            while (cpu()<until);
            double frame=since(start);
            if (edit) {
                require(view.tx==81+op && view.revision==41+op && view.marker==(op==1?0:90));
            } else if (!idle) {
                int n=recovery?2:1;
                require(view.tx==80+n && view.revision==40+n && view.marker==n);
                require(view.obs==(recovery?100:100+samples) && view.part==0);
                require(view.poses.size()==size_t(recovery?scene:entities));
                for (int k=0;k<int(view.poses.size());++k)
                    require(view.poses[k]==pose(k,recovery?0:samples));
            }
            if (i>=0) std::printf("wall,%s,%.3f,%.3f,%.3f\n",
                                   edit?ops[op]:shape.c_str(),ack,elapsed,frame);
        }
    }
    server.join();
    close(fd[0]); close(fd[1]);
}
#else
// Separate, untimed control. A stalled viewer drains four absolute patches.
// Insert a second retained edit at each possible boundary in the input.
void check_backlog(const Format& fmt,int boundary,bool fold) {
    auto events=burst(false,true,false).front().responses;
    events.insert(events.begin()+1+boundary,commit_event(82,42,2,false,"edit.apply"));
    for (size_t i=2+boundary;i<events.size();++i)
        events[i].tree.at("params").at("target")=target(42);
    vector<Msg> queue;
    for (auto& m:events) {
        if (!fold || m.lane!=bulk || queue.empty() || queue.back().lane!=bulk) {
            queue.push_back(std::move(m));
            continue;
        }
        // This fixed projection has one coalescing key and identical row order.
        // Combine actual patches. Never read a future pose to fill a missing field.
        const auto& a=queue.back().tree.at("params");
        auto& b=m.tree.at("params");
        require(a.at("target")==b.at("target") && a.at("stream").at("sequence")==b.at("base"));
        for (int i=0;i<entities;++i) {
            const auto& old=a.at("changes").at(i);
            auto& row=b.at("changes").at(i);
            require(old.at("id")==row.at("id"));
            for (const auto& [field,value]:old.at("values").items())
                if (!row.at("values").contains(field)) row.at("values")[field]=value;
        }
        int first=a.at("base").get<int>()+1, last=b.at("stream").at("sequence");
        b.at("base")=first-1;
        b["delivery"]["mode"]="summary";
        b["delivery"]["covered_range"]={{"first_sequence",first},{"last_sequence",last},
                                          {"count",last-first+1}};
        queue.back()=std::move(m);
    }
    require(queue.size()==size_t(fold?2+(boundary>0)+(boundary<samples):2+samples));
    View view(entities);
    for (auto& m:queue) {
        auto body=encode(m,fmt);
        auto decoded=decode(fmt.cbor(m.lane),body.data(),body.size());
        require(decoded==m.tree);
        view.reduce(decoded);
        if (m.lane==control) {
            require(view.marker==view.tx-80);
            require(view.obs==100+(view.tx==81?0:boundary));
        }
        for (int i=0;i<entities;++i) require(view.poses[i]==pose(i,view.obs-100));
    }
    require(view.tx==82 && view.revision==42 && view.obs==104 && view.marker==2);
}
int main() {
    for (auto name:{"json","cbor","split"})
        for (int boundary=0;boundary<=samples;++boundary)
            for (bool fold:{false,true}) check_backlog({name},boundary,fold);
    std::puts("Passed 3 codecs x 5 edit positions x 2 delivery policies");
}
#endif
