#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <numeric>
#include <random>
#include <unordered_set>
#include <vector>
struct Pair {int a,b,score;};
using U=uint32_t;
int main(){
    int n=28,s;scanf("%d",&s);std::vector<U> start(s);
    for(auto& x:start)scanf("%u",&x);
    for(int mode=0;mode<3;mode++)for(int seed=0;seed<256;seed++){
        std::mt19937 rng(20261204+seed);
        std::vector<int> channels(n);std::iota(channels.begin(),channels.end(),0);
        std::vector<U> rows=start;std::vector<Pair> layer;
        while(channels.size()>1){
            std::unordered_set<U> seen(rows.begin(),rows.end());
            std::vector<Pair> pairs;
            for(size_t i=0;i<channels.size();i++)for(size_t j=i+1;j<channels.size();j++)
                pairs.push_back({channels[i],channels[j],0});
            std::shuffle(pairs.begin(),pairs.end(),rng);
            Pair best{-1,-1,-1};int legal=0;
            for(auto e:pairs){
                U mask=(1u<<e.a)|(1u<<e.b);bool changes=false;
                if(mode)for(auto x:rows){
                    if((x>>e.a&1)&&!(x>>e.b&1)){changes=true;e.score+=seen.count(x^mask);}
                }
                if(mode&&!changes)continue;
                if(e.score>best.score)best=e;
                if(++legal==(mode==1?6:1))break;
            }
            if(best.a<0)break;
            layer.push_back(best);
            for(int i:{best.a,best.b})channels.erase(std::find(channels.begin(),channels.end(),i));
            for(auto& x:rows)if((x>>best.a&1)&&!(x>>best.b&1))x^=(1u<<best.a)|(1u<<best.b);
            std::sort(rows.begin(),rows.end());rows.erase(std::unique(rows.begin(),rows.end()),rows.end());
        }
        printf("%d %d %zu",mode,seed,rows.size());for(auto e:layer)printf(" %d,%d",e.a,e.b);puts("");
    }
}
