#include <array>
#include <cstdint>
#include <iostream>
#include <random>
#include <vector>
#include <set>
using Mask = std::array<uint64_t,16>;
int main(int argc,char**argv){
    std::vector<int> prefix;
    for(int i=1;i<argc;i++) prefix.push_back(std::stoi(argv[i]));
    Mask base;
    base.fill(~uint64_t(0));
    std::array<Mask,1024> edges{};
    for(int i=0;i<1024;i++) {
        for(int j=0;j<1024;j++) if(__builtin_popcount(i^j)>=4)
            edges[i][j/64] |= uint64_t(1)<<(j%64);
    }
    for(int i:prefix) for(int b=0;b<16;b++) base[b]&=edges[i][b];
    std::set<int> seen;
    for(int x=0;x<1024;x++){
        if(!((base[x/64]>>(x%64))&1)) continue;
        std::cout<<x;
        for(int seed=0;seed<256;seed++){
            std::seed_seq seeds{20261203,int(prefix.size()),x,seed};
            std::mt19937 rng(seeds);
            Mask active=base;
            for(int b=0;b<16;b++) active[b]&=edges[x][b];
            std::vector<int> code=prefix;
            code.push_back(x);
            for(;;){
                std::array<int,1024> ties;
                int best=-1,count=0;
                for(int b=0;b<16;b++){
                    auto scan=active[b];
                    while(scan){
                        int w=64*b+__builtin_ctzll(scan);
                        scan&=scan-1;
                        int degree=0;
                        for(int j=0;j<16;j++) degree+=__builtin_popcountll(active[j]&edges[w][j]);
                        if(degree>best){ best=degree; count=0; }
                        if(degree==best) ties[count++]=w;
                    }
                }
                if(!count) break;
                int w=ties[std::uniform_int_distribution<int>(0,count-1)(rng)];
                code.push_back(w);
                for(int b=0;b<16;b++) active[b]&=edges[w][b];
            }
            std::cout<<" "<<code.size();
            if(seen.insert(int(code.size())).second){
                std::cerr<<seed;
                for(int w:code) std::cerr<<" "<<w;
                std::cerr<<"\n";
            }
        }
        std::cout<<"\n";
    }
}
