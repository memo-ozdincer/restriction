#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <vector>
using Map=uint64_t;
using U=uint32_t;
#include "../selection_safe_prune/bound.hpp"
#include "../selection_safe_prune/lmc.hpp"
#include "../alphabound_residual_20261205/host.hpp"
#include "projection.hpp"

template<int N> void census(){
    Projection<N> table;
    constexpr U mask=(1<<N)-1;
    U id=0;
    for(int i=0;i<N;i++)id|=1u<<(i*(N+1));
    std::vector<U> queue{id};
    std::vector<int8_t> dist(1u<<(N*N),-1),base(dist.size());
    std::vector<uint8_t> exact;
    dist[id]=0;uint64_t probes=0;
    for(size_t p=0;p<queue.size();p++){
        U m=queue[p];Map packed=0;
        for(int i=0;i<N;i++){
            U row=(m>>(N*i))&mask;
            packed|=Map(row)<<(6*i);
            for(int j=0;j<N;j++)if(i!=j){
                U next=m^(row<<(N*j));
                if(dist[next]<0){dist[next]=dist[m]+1;queue.push_back(next);}
            }
        }
        Map mt=transpose_map<N>(packed);
        base[m]=std::max({bound<N>(packed,true),lmc_bound<N>(packed,mt),host_direction<N>(packed),host_direction<N>(mt)});
        assert(base[m]<=dist[m]);
        assert(!table.exceeds(packed,dist[m],true,probes) && !table.exceeds(mt,dist[m],true,probes));
        uint8_t flags=0;
        if(base[m]<dist[m]){
            for(int arm=0;arm<2;arm++)
                if(table.exceeds(packed,dist[m]-1,arm,probes)||table.exceeds(mt,dist[m]-1,arm,probes))flags|=1u<<arm;
        }
        exact.push_back(flags);
    }
    long histogram[8]={},already=0;
    for(size_t p=0;p<queue.size();p++){
        U m=queue[p];
        if(base[m]==dist[m]){already++;continue;}
        int minimum=127;
        for(int i=0;i<N;i++)for(int j=0;j<N;j++)if(i!=j)
            minimum=std::min(minimum,int(base[m^(((m>>(N*i))&mask)<<(N*j))]));
        assert(minimum+1<=dist[m]);
        histogram[exact[p]|(minimum+1==dist[m]?4:0)]++;
    }
    assert(already==(N==4?17107:3677893));
    std::cout<<"{\"width\":"<<N<<",\"base_exact\":"<<already<<",\"table_states\":"<<table.states
             <<",\"table_bytes\":"<<(1u<<(3*N))<<",\"residual_mask_counts\":[";
    for(int i=0;i<8;i++)std::cout<<(i?",":"")<<histogram[i];
    std::cout<<"]}"<<std::endl;
}
int main(){census<4>();census<5>();}
