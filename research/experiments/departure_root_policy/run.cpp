#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <random>
#include <vector>
#include <string>
#include <iostream>

using Mask=std::array<uint64_t,16>;
using Graph=std::array<Mask,1024>;
using Policy=std::array<double,160>;
int pick(std::mt19937 &rng,int n){return std::uniform_int_distribution<int>(0,n-1)(rng);}
std::vector<int> run(const Graph &g,int seed,int at,int bin,int &scores){
    std::mt19937 rng(seed);
    Mask active; active.fill(~uint64_t(0));
    std::vector<int> code;
    while(true){
        std::array<int,1024> ties,words,degree;
        int best=-1,t=0,n=0;
        bool depart=int(code.size())+1==at;
        for(int b=0;b<16;b++) for(auto mask=active[b];mask;mask&=mask-1){
            int w=b*64+__builtin_ctzll(mask),d=0;
            if(!depart || bin>=0){
                for(int j=0;j<16;j++) d+=__builtin_popcountll(active[j]&g[w][j]);
                scores++;
            }
            if(depart){words[n++]=w;degree[w]=d;}
            if(d>best){t=0;best=d;}
            if(d==best) ties[t++]=w;
        }
        if(!t) break;
        int w;
        if(depart && bin>=0){
            std::shuffle(words.begin(),words.begin()+n,rng);
            std::stable_sort(words.begin(),words.begin()+n,[&](int a,int b){return degree[a]>degree[b];});
            int lo=bin*n/4,hi=(bin+1)*n/4;
            w=words[lo+pick(rng,std::max(1,hi-lo))];
        } else w=ties[pick(rng,t)];
        code.push_back(w);
        for(int j=0;j<16;j++) active[j]&=g[w][j];
    }
    return code;
}
Policy softmax(Policy z){
    double mx=*std::max_element(z.begin(),z.end()),total=0;
    for(auto &v:z){v=std::exp(v-mx);total+=v;}
    for(auto &v:z)v/=total;
    return z;
}
int main(int argc,char **argv){
    if(argc!=2) return 1;
    int seed=std::stoi(argv[1]);
    Graph g{};
    for(int a=0;a<1024;a++)for(int b=0;b<1024;b++)
        if(__builtin_popcount(a^b)>=4)g[a][b/64]|=uint64_t(1)<<(b%64);
    std::string suffix=std::to_string(seed)+".txt";
    std::ofstream train("train"+suffix),test("test"+suffix),policy("policy"+suffix);
    std::mt19937 choose(50123+seed);
    Policy z{};std::array<int,160> rewards{};
    double baseline=0;
    for(int i=0;i<10240;i++){
        auto p=softmax(z);
        int action=std::discrete_distribution<int>(p.begin(),p.end())(choose);
        int draw=1070000+seed*30000+i;
        for(int mode=0;mode<2;mode++){
            int a=mode?i%160:action, scores=0;
            auto path=run(g,draw,a/4+1,a%4,scores);
            int r=path.size()==40;
            train<<i<<" "<<mode<<" "<<draw<<" "<<a<<" "<<path.size()<<" "<<scores<<"\n";
            if(mode){rewards[a]+=r;continue;}
            double change=.8*(r-baseline);
            for(int j=0;j<160;j++)z[j]-=change*p[j];
            z[a]+=change;baseline+=.01*(r-baseline);
        }
    }
    auto p=softmax(z);
    int fixed=std::max_element(rewards.begin(),rewards.end())-rewards.begin();
    for(int a=0;a<160;a++)policy<<std::setprecision(16)<<a<<" "<<p[a]<<" "<<rewards[a]<<"\n";
    for(int i=0;i<2048;i++){
        int learned=std::discrete_distribution<int>(p.begin(),p.end())(choose);
        int blind=pick(choose,40)+1;
        for(int mode=0;mode<4;mode++){
            int a=mode==0?learned:fixed;
            int at=mode<2?a/4+1:(mode==2?blind:0),bin=mode<2?a%4:-1;
            int draw=2070000+seed*30000+i,scores=0;
            auto path=run(g,draw,at,bin,scores);
            test<<i<<" "<<mode<<" "<<draw<<" "<<at<<" "<<bin<<" "<<scores;
            for(int w:path)test<<" "<<w;
            test<<"\n";
        }
    }
    return 0;
}
