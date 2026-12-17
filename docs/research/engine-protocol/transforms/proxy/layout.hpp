// Synthetic transform bodies only. These narrow fixture readers are not network parsers.
#pragma once
#include "json.hpp"
#include <algorithm>
#include <array>
#include <bit>
#include <charconv>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <span>
#include <stdexcept>
#include <string>
#include <vector>

using J = nlohmann::json;
using Bytes = std::vector<uint8_t>;
using std::string;
using std::to_string;
using std::vector;
using Pose = std::array<double,10>;
constexpr std::array fields{"x","y","z","qx","qy","qz","qw","sx","sy","sz"};
constexpr size_t max_rows=16384, max_frame=16*1024*1024;
static_assert(std::endian::native==std::endian::little && sizeof(double)==8 &&
              std::numeric_limits<double>::is_iec559);

void check(bool ok) { if (!ok) throw std::runtime_error("trace mismatch"); }

struct Batch {
    vector<uint32_t> ids, generations;
    vector<uint16_t> masks;
    vector<double> values;
    Batch(size_t n,size_t v) : ids(n),generations(n),masks(n),values(v) {}
    bool operator==(const Batch&) const = default;
    void validate() const {
        size_t count=0;
        for (size_t i=0;i<ids.size();++i) {
            check((!i || ids[i-1]<ids[i]) && generations[i]>0 && masks[i]>0 && masks[i]<1024);
            count+=std::popcount(masks[i]);
        }
        check(count==values.size());
        for (double x:values) check(std::isfinite(x));
    }
    template<typename F> void columns(F visit) const {
        visit(ids,70); visit(generations,70); visit(masks,69); visit(values,86);
    }
};

// The earlier text-key, per-row shape is a control for the direct column readers.
string identity(uint32_t id,uint32_t generation) {
    return "live:w4:e"+to_string(id)+":g"+to_string(generation);
}
Bytes named(const Batch& b,bool cbor) {
    J rows=J::array();
    size_t at=0;
    for (size_t i=0;i<b.ids.size();++i) {
        J row=J::object();
        for (int j=0;j<10;++j)
            if (b.masks[i]&(1<<j)) row[fields[j]]=b.values[at++];
        rows.push_back({{"id",identity(b.ids[i],b.generations[i])},{"values",std::move(row)}});
    }
    if (cbor) return J::to_cbor(rows);
    auto s=rows.dump();
    return {s.begin(),s.end()};
}
void read_named(Batch& b,const Bytes& data,bool cbor) {
    auto rows=cbor?J::from_cbor(data):J::parse(data);
    check(rows.is_array() && rows.size()==b.ids.size());
    size_t at=0;
    for (size_t i=0;i<rows.size();++i) {
        const auto& row=rows.at(i);
        const auto& id=row.at("id").get_ref<const string&>();
        auto sep=id.find(":g",9);
        check(id.starts_with("live:w4:e") && sep!=string::npos);
        auto start=id.data(), end=start+id.size();
        auto a=std::from_chars(start+9,start+sep,b.ids[i]);
        auto z=std::from_chars(start+sep+2,end,b.generations[i]);
        check(a.ec==std::errc{} && z.ec==std::errc{} && a.ptr==start+sep && z.ptr==end);
        const auto& values=row.at("values");
        for (int j=0;j<10;++j) {
            if (auto v=values.find(fields[j]);v!=values.end()) {
                b.masks[i]|=1<<j;
                b.values.at(at++)=v->get<double>();
            }
        }
        check(values.size()==size_t(std::popcount(b.masks[i])));
    }
    check(at==b.values.size());
}

template<class T> void little(Bytes& out,T value) {
    auto raw=std::bit_cast<std::array<uint8_t,sizeof(T)>>(value);
    out.insert(out.end(),raw.begin(),raw.end());
}
void big(Bytes& out,uint64_t x,int bytes) {
    for (int k=bytes-1;k>=0;--k) out.push_back(uint8_t(x>>(8*k)));
}
void head(Bytes& out,uint8_t type,uint32_t n) {
    if (n<24) out.push_back(type+n);
    else {
        int k=n<=255?0:n<=65535?1:2;
        out.push_back(type+24+k); big(out,n,1<<k);
    }
}
void number(Bytes& out,double x) {
    if (double(float(x))==x) {
        out.push_back(0xfa); big(out,std::bit_cast<uint32_t>(float(x)),4);
    } else {
        out.push_back(0xfb); big(out,std::bit_cast<uint64_t>(x),8);
    }
}
void number(Bytes& out,uint32_t x) { head(out,0,x); }
void number(Bytes& out,uint16_t x) { head(out,0,x); }

enum class Format { json,cbor,packed,typed,json_map,cbor_map };
constexpr std::array modes{"json","cbor","packed","typed","json-map","cbor-map"};
Bytes encode(const Batch& b,Format mode) {
    if (mode==Format::json_map || mode==Format::cbor_map)
        return named(b,mode==Format::cbor_map);
    Bytes out;
    size_t n=b.ids.size(), v=b.values.size();
    const bool json=mode==Format::json, cbor=mode==Format::cbor;
    const bool packed=mode==Format::packed;
    out.reserve(64+(json?28*n+26*v:cbor?13*n+9*v:10*n+8*v));
    if (packed) {
        out.insert(out.end(),{'I','T',1,0});
        little(out,uint32_t(n)); little(out,uint32_t(v));
    } else out.push_back(json?'[':0x84);
    int column=0;
    b.columns([&](const auto& xs,int tag) {
        if (json) {
            if (column++) out.push_back(',');
            out.push_back('[');
            for (size_t i=0;i<xs.size();++i) {
                if (i) out.push_back(',');
                char buf[32];
                auto [end,error]=std::to_chars(buf,buf+sizeof buf,xs[i]);
                check(error==std::errc{});
                out.insert(out.end(),buf,end);
            }
            out.push_back(']');
        } else if (cbor) {
            head(out,0x80,xs.size());
            for (auto x:xs) number(out,x);
        } else {
            const size_t bytes=xs.size()*sizeof(xs[0]);
            if (!packed) { head(out,0xc0,tag); head(out,0x40,bytes); }
            auto p=reinterpret_cast<const uint8_t*>(xs.data());
            out.insert(out.end(),p,p+bytes);
        }
    });
    if (json) out.push_back(']');
    return out;
}

struct Reader {
    const uint8_t *p, *end;
    uint8_t take() { check(p<end); return *p++; }
    void want(uint8_t x) { check(take()==x); }
    void copy(void* dest,size_t bytes) {
        check(bytes<=size_t(end-p));
        std::memcpy(dest,p,bytes); p+=bytes;
    }
    uint64_t big(int bytes) {
        uint64_t x=0;
        for (int i=0;i<bytes;++i) x=(x<<8)|take();
        return x;
    }
    uint32_t head(uint8_t type) {
        auto first=take();
        check((first&0xe0)==type);
        int size=first&31;
        check(size<=26);
        return size<24?size:big(1<<(size-24));
    }
    void number(double& x) {
        auto code=take();
        check(code==0xfa || code==0xfb);
        x=code==0xfa?double(std::bit_cast<float>(uint32_t(big(4)))):std::bit_cast<double>(big(8));
    }
    void number(uint32_t& x) { x=head(0); }
    void number(uint16_t& x) { auto n=head(0); check(n<=65535); x=n; }
    template<typename T> void column(vector<T>& xs,int tag,Format mode,int index) {
        if (mode==Format::json) {
            if (index) want(',');
            want('[');
            for (size_t i=0;i<xs.size();++i) {
                if (i) want(',');
                auto r=std::from_chars(reinterpret_cast<const char*>(p),
                                       reinterpret_cast<const char*>(end),xs[i]);
                check(r.ec==std::errc{});
                p=reinterpret_cast<const uint8_t*>(r.ptr);
            }
            want(']');
        } else if (mode==Format::cbor) {
            check(head(0x80)==xs.size());
            for (auto& x:xs) number(x);
        } else {
            size_t bytes=xs.size()*sizeof(T);
            if (mode==Format::typed) check(head(0xc0)==uint32_t(tag) && head(0x40)==bytes);
            copy(xs.data(),bytes);
        }
    }
};

Batch decode(const Bytes& data,Format mode,size_t n,size_t v) {
    check(n>0 && n<=max_rows && v>=n && v<=10*n && data.size()<=max_frame);
    Batch b(n,v);
    if (mode==Format::json_map || mode==Format::cbor_map)
        read_named(b,data,mode==Format::cbor_map);
    else {
        Reader in{data.data(),data.data()+data.size()};
        if (mode==Format::packed) {
            in.want('I'); in.want('T'); in.want(1); in.want(0);
            uint32_t nr, nv;
            in.copy(&nr,4); in.copy(&nv,4);
            check(nr==n && nv==v);
        } else in.want(mode==Format::json?'[':0x84);
        in.column(b.ids,70,mode,0);
        in.column(b.generations,70,mode,1);
        in.column(b.masks,69,mode,2);
        in.column(b.values,86,mode,3);
        if (mode==Format::json) in.want(']');
        check(in.p==in.end);
    }
    b.validate();
    return b;
}
