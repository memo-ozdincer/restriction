#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <random>
#include <set>
#include <vector>

using Word = uint32_t;
using Words = std::vector<Word>;
int count(Word w) { return __builtin_popcount(w); }
int intersection(Word a, Word b) { return count(a & b); }

Words combinations(int n, int k) {
    Words out;
    for (uint64_t x=(1ULL<<k)-1; x<(1ULL<<n);) {
        out.push_back(x);
        uint64_t low=x&-x, next=x+low;
        x=next|(((next^x)/low)>>2);
    }
    return out;
}

struct Components {
    std::vector<int> parent;
    explicit Components(int n):parent(n) { std::iota(parent.begin(),parent.end(),0); }
    int root(int i) { return i==parent[i] ? i : parent[i]=root(parent[i]); }
    void join(int i,int j) { parent[root(i)]=root(j); }
};

struct Result {
    bool gained=false;
    int pairs=0, eligible=0, successful_pairs=0, allowed=0, moved=0;
    int max_components=0, anchor_a=-1,anchor_b=-1;
    Word addition=0;
    Words next;
};

Result sweep(const Words &code, int n, int k, int t, std::mt19937 &rng,
             bool target_conditioned, bool exhaustive) {
    Result out;
    std::vector<std::pair<int,int>> pairs;
    for(int a=0;a<n;a++) for(int b=0;b<a;b++) pairs.emplace_back(a,b);
    std::shuffle(pairs.begin(),pairs.end(),rng);
    Words residuals;
    for(auto r:combinations(n,k-1))
        if(std::none_of(code.begin(),code.end(),[&](auto w){return intersection(r,w)>=t;}))
            residuals.push_back(r);
    std::shuffle(residuals.begin(),residuals.end(),rng);
    for(auto [a,b]:pairs) {
        out.pairs++;
        Word bit=1u<<a, other=1u<<b, mask=bit|other;
        std::vector<int> active, both;
        for(int i=0;i<(int)code.size();i++){
            if(count(code[i]&mask)==1) active.push_back(i);
            if((code[i]&mask)==mask) both.push_back(i);
        }
        Components components(active.size());
        for(int i=0;i<(int)active.size();i++) for(int j=0;j<i;j++)
            if(intersection(code[active[i]]&~mask, code[active[j]]&~mask)==t-1)
                components.join(i,j);
        std::set<int> roots;
        for(int i=0;i<(int)active.size();i++) roots.insert(components.root(i));
        out.max_components=std::max(out.max_components,(int)roots.size());
        std::vector<int> neutral(active.size());
        for(int r:roots) neutral[r]=rng()&1;
        auto apply=[&](const std::vector<int>& flips) {
            Words c=code;
            for(int i=0;i<(int)active.size();i++) if(flips[components.root(i)]) c[active[i]]^=mask;
            return c;
        };
        if(out.pairs==1) out.next=apply(neutral);
        bool pair_success=false;
        for(auto r:residuals){
            if(r&mask) continue;
            if(std::any_of(both.begin(),both.end(),[&](int i){return intersection(r,code[i])>=t-1;}))continue;
            out.eligible++;
            for(Word label:{bit,other}){
                std::vector<int> flips=neutral;
                if(target_conditioned) std::fill(flips.begin(),flips.end(),-1);
                bool valid=true;
                for(int i=0;i<(int)active.size();i++){
                    Word w=code[active[i]];
                    if(intersection(w,r)<t-1)continue;
                    int root=components.root(i), required=bool(w&label);
                    if(flips[root]>=0 && flips[root]!=required){valid=false;break;}
                    flips[root]=required;
                }
                if(!valid)continue;
                pair_success=true;
                out.allowed++;
                if(!out.gained){
                    out.gained=true;
                    for(int root:roots) if(flips[root]<0)flips[root]=0;
                    out.next=apply(flips);
                    out.addition=r|label;
                    out.moved=0;
                    for(int i=0;i<(int)code.size();i++) out.moved+=code[i]!=out.next[i];
                    out.next.push_back(out.addition);
                    out.anchor_a=a;out.anchor_b=b;
                }
                if(!exhaustive) return out;
            }
        }
        out.successful_pairs+=pair_success;
    }
    return out;
}

void verify(const Words &c,int n,int k,int t){
 for(int i=0;i<(int)c.size();i++){
    if(count(c[i])!=k || c[i]>=(1u<<n))std::abort();
    for(int j=0;j<i;j++)if(intersection(c[i],c[j])>=t) std::abort();
 }
}
int main(int argc,char**argv) {
    if(argc!=7)return 2;
    int n=atoi(argv[1]),k=atoi(argv[2]),t=atoi(argv[3]),seed=atoi(argv[4]),mode=atoi(argv[5]),steps=atoi(argv[6]);
    std::mt19937 rng(seed);
    Words c;
    if(mode==2){Word w;while(std::cin>>w)c.push_back(w);}
    else {
        Words all=combinations(n,k);std::shuffle(all.begin(),all.end(),rng);
        for(auto w:all)if(std::none_of(c.begin(),c.end(),[&](auto x){return intersection(x,w)>=t;}))c.push_back(w);
    }
    verify(c,n,k,t);
    std::cout<<"start"; for(auto w:c)std::cout<<" "<<w;std::cout<<"\n";
    for(int i=0;i<steps;i++){
        auto s=sweep(c,n,k,t,rng,mode!=0,mode==2);
        std::cout<<"sweep "<<i<<" "<<c.size()<<" "<<s.gained<<" "<<s.pairs<<" "<<s.eligible<<" "<<s.successful_pairs<<" "<<s.allowed<<" "<<s.max_components<<" "<<s.moved<<" "<<s.anchor_a<<" "<<s.anchor_b<<" "<<s.addition<<"\n";
        c=s.next;verify(c,n,k,t);
    }
    std::cout<<"end"; for(auto w:c)std::cout<<" "<<w;std::cout<<"\n";
}
