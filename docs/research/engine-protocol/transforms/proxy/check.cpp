// Untimed cross-check. Use a second reader for the fixture grammar.
#include "trace.hpp"
#include <iostream>
template<typename F> void reject(F f) {
    try { f(); } catch (const std::exception&) { return; }
    throw std::runtime_error("bad body accepted");
}

// Exercise the trace oracle separately. No mutation goes to a real engine.
void require_history(Format fmt) {
    Model view(sparse);
    for (int k=1;k<=3;++k) {
        Step s{sparse,k,0};
        auto batch=decode(encode(capture(s),fmt),fmt,s.n(),s.values());
        // A visual update cannot stand in for an omitted apply, undo or redo.
        reject([&]{view.apply(s,batch);});
        check(int(view.history.size())==k-1 && view.obs==99+k);
        auto altered=s.fact();
        altered["params"]["before"]=99;
        reject([&]{view.commit(s,altered);});
        view.commit(s,s.fact());
        auto recycled=batch;
        ++recycled.generations.front();
        reject([&]{view.apply(s,recycled);});
        view.apply(s,batch);
        view.verify(s);
    }
    check(view.history.size()==3 && view.history[1].op=="edit.undo" &&
          view.history[2].op=="edit.redo" && view.marker==1);
    view.history.front().before=99;
    reject([&]{view.verify(Step{sparse,3,0});});

    Model staged(snapshot);
    Step s{snapshot,1,0};
    auto full_view=decode(encode(capture(s),fmt),fmt,s.n(),s.values());
    staged.apply(s,full_view);
    reject([&]{staged.verify(s);}); // missing post-watermark fact
    staged.commit(s,s.fact());
    staged.verify(s);
}

int main() {
    // Independent byte fixture: slot 23, generation 1, only X present, X = 1.5.
    const Bytes golden{0x49,0x54,1,0, 1,0,0,0, 1,0,0,0, 23,0,0,0,
                       1,0,0,0, 1,0, 0,0,0,0,0,0,0xf8,0x3f};
    Batch one(1,1);
    one.ids[0]=23; one.generations[0]=1; one.masks[0]=1; one.values[0]=1.5;
    check(encode(one,Format::packed)==golden && decode(golden,Format::packed,1,1)==one);
    Batch sample(3,6);
    sample.ids={23,256,70001};
    sample.generations={1,2,3};
    sample.masks={1,3,0x380};
    sample.values={1.5,-0.0137,0.0,0.1,2.13,1.0};
    for (size_t i=0;i<modes.size();++i) {
        auto fmt=Format(i);
        require_history(fmt);
        auto body=encode(sample,fmt);
        check(decode(body,fmt,3,6)==sample);
        for (size_t j=0;j<modes.size();++j)
            if (j!=i) reject([&]{decode(body,Format(j),3,6);});
        J expected=J::array({sample.ids,sample.generations,sample.masks,sample.values});
        if (fmt==Format::json) check(J::parse(body)==expected);
        if (fmt==Format::cbor) check(J::from_cbor(body)==expected);
        if (fmt==Format::typed) {
            auto cols=J::from_cbor(body,true,true,J::cbor_tag_handler_t::store);
            int k=0;
            sample.columns([&](const auto& xs,int tag) {
                const auto& bytes=cols.at(k++).get_binary();
                check(bytes.subtype()==uint64_t(tag) && bytes.size()==xs.size()*sizeof(xs[0]));
                check(std::memcmp(xs.data(),bytes.data(),bytes.size())==0);
            });
        }
        if (fmt==Format::packed) {
            check(body.size()==12+30+48);
            for (int pos:{0,2,3,4,8,36,37}) {
                auto bad=body;
                bad[pos]^=0xff;
                reject([&]{decode(bad,fmt,3,6);});
            }
        }
        if (fmt==Format::typed) {
            auto wrong=body;
            wrong[2]=66; // big-endian unsigned instead of little-endian
            reject([&]{decode(wrong,fmt,3,6);});
        }
        reject([&]{decode(body,fmt,3,5);});
        reject([&]{decode(body,fmt,max_rows+1,6);});
        body.push_back('!');
        reject([&]{decode(body,fmt,3,6);});
        body.resize(body.size()-2);
        reject([&]{decode(body,fmt,3,6);});
        auto dup=sample;
        dup.ids[2]=dup.ids[1];
        reject([&]{decode(encode(dup,fmt),fmt,3,6);});
        std::cout<<modes[i]<<" passed\n";
    }
}
