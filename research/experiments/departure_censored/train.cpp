#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <string>
#include <vector>

using Mask = std::array<uint64_t,16>;
using Graph = std::array<Mask,1024>;

bool release(const Graph &edges, Mask active, int length, int goal, std::mt19937 &rng) {
    while (length<goal) {
        std::array<int,1024> ties;
        int best=-1, count=0;
        for (int b=0; b<16; b++) {
            auto scan=active[b];
            while (scan) {
                int w=64*b+__builtin_ctzll(scan);
                scan &= scan-1;
                int d=0;
                for (int j=0;j<16;j++) d+=__builtin_popcountll(active[j]&edges[w][j]);
                if (d>best) {best=d;count=0;}
                if (d==best) ties[count++]=w;
            }
        }
        if (!count) return false;
        int w=ties[std::uniform_int_distribution<int>(0,count-1)(rng)];
        for (int j=0;j<16;j++) active[j]&=edges[w][j];
        ++length;
    }
    return true;
}

int main(int argc,char **argv) {
    if (argc!=3) return 1;
    int goal=std::stoi(argv[1]), seed=std::stoi(argv[2]);
    Graph edges{};
    Mask base;
    base.fill(~uint64_t(0));
    for (int i=0;i<1024;i++)
        for (int j=0;j<1024;j++)
            if (__builtin_popcount(i^j)>=4)
                edges[i][j/64]|=uint64_t(1)<<(j%64);
    for(int w:{3,12,48,192,768,86})
        for (int j=0;j<16;j++) base[j]&=edges[w][j];
    std::vector<int> words;
    for(int w=0;w<1024;w++)
        if((base[w/64]>>(w%64))&1) words.push_back(w);
    const int k=int(words.size());
    std::vector<double> logits(k,0), probs(k);
    std::string stem="train-"+std::to_string(goal)+"-"+std::to_string(seed);
    std::ofstream log(stem+".txt"), archive(stem+".dat",std::ios::binary);
    std::mt19937 choose(67000+seed), tie(97000+seed);
    double baseline=0, rate=.25;
    for(int t=0;t<=65536;t++) {
        double mx=*std::max_element(logits.begin(),logits.end());
        double z=0;
        for(int i=0;i<k;i++) {probs[i]=std::exp(logits[i]-mx); z+=probs[i];}
        for(double &v:probs) v/=z;
        if((t==0 || t>=256) && (t&(t-1))==0) {
            log<<std::setprecision(16)<<t;
            for(double v:probs) log<<" "<<v;
            log<<"\n";
        }
        if(t==65536)break;
        double u=std::generate_canonical<double,53>(choose);
        int a=0;
        while(a<k-1 && (u-=probs[a])>0) ++a;
        Mask active=base;
        for(int j=0;j<16;j++) active[j]&=edges[words[a]][j];
        bool r=release(edges,active,7,goal,tie);
        int packed=2*words[a]+int(r);
        archive.put(char(packed&255)); archive.put(char(packed>>8));
        double delta=rate*(double(r)-baseline);
        for(int j=0;j<k;j++) logits[j]-=delta*probs[j];
        logits[a]+=delta;
        baseline+=.01*(double(r)-baseline);
    }
}
