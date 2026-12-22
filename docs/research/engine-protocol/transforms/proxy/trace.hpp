// One deterministic script for all layouts. All times below are nanoseconds.
#pragma once
#include "layout.hpp"
#include <optional>

enum Work { sparse,burst,snapshot,dense };
constexpr std::array names{"sparse","burst","snapshot","dense"};
constexpr int64_t second=1'000'000'000;
constexpr int scene=4096, full=8192, crowd=16384, edited=17;
constexpr int warmups[]={3,6,3,6}, rounds[]={21,60,20,60}, rate[]={10,60,8,60};
struct Step {
    Work work;
    int k; // one-based within the workload, warm-up included
    int64_t due;
    bool measured() const { return k>warmups[work]; }
    bool moving() const { return work==burst || work==dense; }
    int entities() const { return work==snapshot?full:work==dense?crowd:scene; }
    int n() const { return work==sparse?1:entities(); }
    int values() const { return n()*std::popcount(unsigned(mask())); }
    int id(int row) const { return work==sparse?edited:row; }
    int mask() const {
        if (work==snapshot) return 1023;
        if (work==dense) return 127;
        return work==sparse || k%2?1:2;
    }
    int tx() const { return moving()?(k+14)/15:k; }
    int revision() const { return 40+tx()-(work==snapshot); }
    bool edit() const { return !moving() || (k-1)%15==0; }
    bool request() const { return edit(); }
    const char* operation() const {
        if (work==sparse && k%3==2) return "edit.undo";
        if (work==sparse && k%3==0) return "edit.redo";
        return "edit.apply";
    }
    int value(int t) const {
        if (work!=sparse || !t) return t;
        return (t-1)/3+(t%3!=2);
    }
    J scope() const {
        return {{"session","s9"},{"world","w4"},{"projection","poses/v1"},
                {"generation",7},{"authorization_epoch","auth2"},{"content","cg1"}};
    }
    J request_json() const {
        const bool reconnect=work==snapshot;
        J params={{"scope",scope()},{"revision",39+tx()}};
        if (reconnect) params["reason"]="observation.cursor.expired";
        else {
            params["idempotency_key"]="command-"+to_string(k);
            params["safe_point"]={{"observation",100+k-1},{"phase","post_step"},
                                  {"tick",500+k-1},{"epoch",3},{"id","sp-"+to_string(k-1)}};
            if (string(operation())=="edit.apply") {
                params["path"]=work==sparse?"e17.transform.x":"marker";
                params["value"]=value(tx());
            }
        }
        return {{"jsonrpc","2.0"},{"id",k},{"method",reconnect?"session.snapshot":operation()},
                {"params",std::move(params)}};
    }
    J reply() const {
        J result={{"revision",revision()},{"transaction_cursor",80+revision()-40}};
        if (work==snapshot) {
            result["resume_token"]="resume-"+to_string(k);
            result["watermarks"]={{"transaction",79+tx()},{"observation",100+k},{"lifecycle",9}};
            result["marker"]=tx()-1;
        } else result["transaction_id"]=80+tx();
        return {{"jsonrpc","2.0"},{"id",k},{"result",std::move(result)}};
    }
    J fact() const {
        J e={{"schema","ichor.event/1"},{"kind","state.changed"},{"scope",scope()},
             {"stream","transaction"},{"sequence",80+tx()},{"revision",40+tx()},
             {"transaction_id",80+tx()},{"operation",operation()},{"delivery","retain"},
             {"path",work==sparse?"e17.transform.x":"marker"},
             {"before",value(tx()-1)},{"after",value(tx())}};
        return {{"jsonrpc","2.0"},{"method","stream.event"},{"params",std::move(e)}};
    }
    J envelope() const {
        return {{"schema","transform-projection/1"},{"scope",scope()},
                {"kind",work==snapshot?"snapshot":"observation"},{"revision",revision()},
                {"mode","exact"},{"sequence",100+k},{"epoch",3},{"tick",500+k},
                {"phase","post_step"},{"base",work==snapshot?0:99+k},
                {"rows",n()},{"scalars",values()}};
    }
};

vector<Step> script(int64_t start) {
    vector<Step> steps;
    for (auto w:{sparse,burst,snapshot,dense}) {
        for (int k=1;k<=warmups[w]+rounds[w];++k)
            steps.push_back({w,k,start+(k-1)*second/rate[w]});
        start+=(warmups[w]+rounds[w])*second/rate[w];
    }
    return steps;
}
int generation(int id) { return 2+id%5; }
Pose pose(Work work,int i,int k) {
    if (work==dense) {
        // Stereographic coordinates produce a unit quaternion without trigonometry.
        double r=0.1+(i%173+k)*0.00071, a=0.4*r, b=0.7*r;
        double len=r*r+a*a+b*b, d=1+len;
        return {(i*31+k)*0.0137,(11*i+k)*0.03125,(i%13+k)*0.0213,
                2*r/d,2*a/d,2*b/d,(1-len)/d,1,1,1};
    }
    double x=(31*i-512+(k+1)/2)*0.0137, y=(11*i+k/2)*0.03125;
    if (work==sparse) {
        x=i==edited?Step{work,1,0}.value(k):i;
        y=i;
    }
    double r=(i%401-200)*0.003, d=1+r*r;
    return {x,y,(i%13)*0.3,0,0,2*r/d,(1-r*r)/d,1,1,1};
}

Batch capture(const Step& s) {
    Batch b(s.n(),s.values());
    size_t at=0;
    for (int i=0;i<s.n();++i) {
        int id=s.id(i);
        b.ids[i]=id;
        b.generations[i]=generation(id);
        b.masks[i]=s.mask();
        auto v=pose(s.work,id,s.k);
        auto base=pose(s.work,id,s.k-1);
        for (int j=0;j<10;++j) {
            bool changed=s.work==snapshot || base[j]!=v[j];
            check(changed==bool(s.mask()&(1<<j)));
            if (changed) b.values.at(at++)=v[j];
        }
    }
    check(at==b.values.size());
    return b;
}

struct Entry { int tx,revision,before,after; string op; };
struct Model {
    Work work;
    vector<Pose> world;
    vector<Entry> history;
    int obs=100,marker=0;
    explicit Model(Work w) : work(w),world(Step{w,1,0}.entities()) {
        history.reserve(128);
        for (int i=0;i<int(world.size());++i) world[i]=pose(w,i,0);
    }
    void commit(const Step& s,const J& fact) {
        check(fact==s.fact() && int(history.size())+1==s.tx());
        auto& e=fact.at("params");
        check(marker==e.at("before"));
        history.push_back({e.at("transaction_id"),e.at("revision"),marker,e.at("after"),e.at("operation")});
        marker=history.back().after;
    }
    void apply(const Step& s,const Batch& b) {
        check(100+s.k==obs+1 && 40+int(history.size())==s.revision());
        if (s.work==snapshot) std::fill(world.begin(),world.end(),Pose{});
        size_t at=0;
        for (int i=0;i<s.n();++i) {
            int id=s.id(i);
            check(b.ids[i]==uint32_t(id) && b.generations[i]==uint32_t(generation(id)) &&
                  b.masks[i]==s.mask());
            auto& v=world.at(id);
            for (int j=0;j<10;++j)
                if (b.masks[i]&(1<<j)) v[j]=b.values.at(at++);
            check(v==pose(work,id,s.k));
        }
        check(at==b.values.size());
        ++obs;
    }
    void verify(const Step& s) const {
        check(int(history.size())==s.tx() && obs==100+s.k && marker==s.value(s.tx()));
        for (int j=1;j<=s.tx();++j) {
            auto& e=history.at(j-1);
            check(e.tx==80+j && e.revision==40+j && e.before==s.value(j-1) &&
                  e.after==s.value(j) && e.op==Step{work,j,0}.operation());
        }
    }
};
