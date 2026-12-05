#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <vector>
using Map=uint64_t;
#include "../selection_safe_prune/bound.hpp"
#include "../selection_safe_prune/lmc.hpp"
#include "../alphabound_residual_20261205/host.hpp"
using U=uint32_t;
struct Cell {int count=0,blocked=0,unsafe=0,tightgain=0,first_block=-1,first_unsafe=-1;};
template<int N> void run(){
    U id=0;for(int i=0;i<N;i++) id|=U(1)<<(i*(N+1));
    constexpr U mask=(1<<N)-1;
    constexpr int size=1<<(N*N);
    std::vector<int8_t> dist(size,-1),h(size);
    std::vector<U> queue{id};
    std::vector<uint16_t> flags;dist[id]=0;
    for(size_t p=0;p<queue.size();p++){
        U m=queue[p]; Map packed=0;
        int changed=0,single=0,diagonal=0,weight=0,rank=0;
        U pivots[N]={},rows[N];
        for(int i=0;i<N;i++){
            U a=(m>>(N*i))&mask;rows[i]=a;
            packed|=Map(a)<<(6*i);single+=__builtin_popcount(a)==1;
            diagonal+=(a>>i)&1;weight+=__builtin_popcount(a);
            U diff=a^(1<<i);changed+=diff!=0;
            for(int j=N-1;j>=0;j--) if(diff&(1u<<j)){
                if(pivots[j])diff^=pivots[j];else{pivots[j]=diff;rank++;break;}
            }
            for(int j=0;j<N;j++)if(i!=j){
                U v=m^(a<<(N*j));
                if(dist[v]<0){dist[v]=dist[m]+1;queue.push_back(v);}
            }
        }
        Map mt=transpose_map<N>(packed);
        int f29=bound<N>(packed,true),bfj=lmc_bound<N>(packed,mt);
        int host=std::max(host_direction<N>(packed),host_direction<N>(mt));
        h[m]=std::max({bfj,f29,host});assert(h[m]<=dist[m]);
        bool involution=true;
        for(int i=0;i<N;i++){
            U v=0;
            for(U b=rows[i];b;b&=b-1)v^=rows[__builtin_ctz(b)];
            involution&=v==(1u<<i);
        }
        bool bits[]={changed==N,single==N,single==0,diagonal==0,diagonal==N,
                     weight>=2*N,packed==mt,involution,rank==N,rank<=1,
                     bfj==h[m],f29==h[m],host==h[m],h[m]==N,h[m]>N,changed==rank};
        uint16_t flag=0;
        for(int i=0;i<16;i++)if(bits[i])flag|=1u<<i;
        flags.push_back(flag);
    }
    std::vector<Cell> cells(1<<16);
    long base=0, backup_exact=0,plusone_exact=0;
    for(size_t p=0;p<queue.size();p++){
        U m=queue[p];base+=h[m]==dist[m];
        if(m==id){backup_exact++;continue;}
        int next=100;
        for(int i=0;i<N;i++)for(int j=0;j<N;j++)if(i!=j)
            next=std::min(next,int(h[m^(((m>>(N*i))&mask)<<(N*j))]));
        int backup=std::max(int(h[m]),1+next);
        assert(backup<=dist[m]);backup_exact+=backup==dist[m];
        auto& v=cells[flags[p]];v.count++;
        if(next<h[m]){v.blocked++;if(v.first_block<0)v.first_block=m;}
        if(h[m]==dist[m]){v.unsafe++;if(v.first_unsafe<0)v.first_unsafe=m;}
        v.tightgain+=h[m]+1==dist[m];
        plusone_exact+=next>=h[m] && h[m]+1==dist[m];
    }
    std::cerr<<N<<" states "<<queue.size()<<" base_exact "<<base<<" bellman_exact "<<backup_exact
             <<" unit_lift_new_exact "<<plusone_exact<<"\n";
    for(unsigned i=0;i<cells.size();i++){
        auto v=cells[i];if(v.count)std::cout<<i<<" "<<v.count<<" "<<v.blocked<<" "<<v.unsafe<<" "<<v.tightgain<<" "<<v.first_block<<" "<<v.first_unsafe<<"\n";
    }
}
int main(int argc,char** argv){
    if(argc!=2)return 2;
    if(std::string(argv[1])=="4")run<4>();else if(std::string(argv[1])=="5")run<5>();else return 2;
}
