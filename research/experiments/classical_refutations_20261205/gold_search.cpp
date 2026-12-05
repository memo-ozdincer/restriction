// Fixed first-product search for the five-bit Gold cube. Unsigned truth tables.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <vector>

using TT = uint32_t;
using Gate = std::array<TT,2>;
struct Space {
    std::array<TT,32> basis{};
    std::vector<TT> values{0};
    TT reduce(TT x) const {
        for (int i=31;i>=0;--i) if (x & (TT(1)<<i)) x ^= basis[i];
        return x;
    }
    void add(TT x) {
        x = reduce(x);
        if (!x) return;
        basis[31-__builtin_clz(x)] = x;
        size_t n = values.size();
        for (size_t i=0;i<n;++i) values.push_back(values[i]^x);
    }
};
struct Search {
    unsigned long nodes=0;
    bool capped=false;
    int shard=0, shards=1;
    unsigned branches=0, assigned=0;
    std::chrono::steady_clock::time_point start=std::chrono::steady_clock::now();
    std::vector<TT> targets;
    std::vector<Gate> witness;
    bool visit(Space have, Space allowed,int left,std::vector<Gate> path) {
        bool root = nodes==0;
        const auto limit = shards==1 ? 100000UL : 2000000UL;
        if (++nodes>limit || std::chrono::steady_clock::now()-start>std::chrono::seconds(shards==1 ? 60 : 480)) {
            capped=true; return false;
        }
        std::unordered_set<TT> envelope(allowed.values.begin(),allowed.values.end());
        while (true) {
            if (std::all_of(targets.begin(),targets.end(),[&](TT t){return !have.reduce(t);})) {
                witness=path; return true;
            }
            std::unordered_set<TT> reachable(have.values.begin(),have.values.end());
            std::vector<TT> forms;
            for (TT x:have.values) if (x && !(x&1)) forms.push_back(x);
            std::sort(forms.begin(),forms.end());
            std::unordered_map<TT,Gate> escape;
            Gate inside{};
            for (size_t i=0;i<forms.size() && !inside[0];++i) {
                for (size_t j=i+1;j<forms.size();++j) {
                    TT a=forms[i],b=forms[j];
                    if (b>(a^b)) continue;
                    TT p=a&b;
                    if (reachable.count(p)) continue;
                    if (envelope.count(p)) { inside={a,b}; break; }
                    if (left) escape.try_emplace(have.reduce(p),Gate{a,b});
                }
            }
            if (inside[0]) {
                have.add(inside[0]&inside[1]); path.push_back(inside);
                continue;
            }
            if (root) branches=escape.size();
            for (auto &entry:escape) {
                if (root && shards>1) {
                    // Mix the key so low zero bits of truth tables do not bias assignment.
                    uint32_t key=entry.first;
                    key^=key>>16; key*=0x85ebca6bU; key^=key>>13;
                    if (int(key % shards)!=shard) continue;
                    ++assigned;
                }
                auto g=entry.second;
                TT p=g[0]&g[1];
                auto h=have, e=allowed;
                h.add(p); e.add(p);
                path.push_back(g);
                if (visit(h,e,left-1,path)) return true;
                path.pop_back();
                if (capped) return false;
            }
            return false;
        }
    }
};
int main(int argc,char** argv) {
    unsigned left; TT a,b,t;
    if (!(std::cin>>left>>a>>b)) return 2;
    Space have;
    for (unsigned i=0;i<6;++i) {std::cin>>t;have.add(t);}
    Space allowed=have;
    Search s;
    if (argc==3) {
        s.shard=std::stoi(argv[1]); s.shards=std::stoi(argv[2]);
        if (s.shards<2 || s.shard<0 || s.shard>=s.shards) return 2;
    }
    while (std::cin>>t) {s.targets.push_back(t);allowed.add(t);}
    have.add(a&b);allowed.add(a&b);
    bool ok=s.visit(have,allowed,left,{{a,b}});
    std::cout<<(ok?"SAT":s.capped?"UNKNOWN":"UNSAT")<<" "<<s.nodes;
    if (argc==3) std::cout<<" "<<s.branches<<" "<<s.assigned;
    for (auto g:s.witness) std::cout<<" "<<g[0]<<","<<g[1];
    std::cout<<std::endl;
}
