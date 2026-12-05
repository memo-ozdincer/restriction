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
#include "../alphabound_temporal_20261205/saturation.hpp"
#include "two.hpp"
#ifdef AUDIT_FACTORED
#include "factored.hpp"
#endif
template<int N> void run(){
    auto start=std::chrono::steady_clock::now();
    constexpr U mask=(1<<N)-1;
    U id=0;for(int i=0;i<N;i++) id|=1u<<(i*(N+1));
    std::vector<int8_t> dist(1u<<(N*N),-1),base(dist.size()),strength(dist.size());
    std::vector<int8_t> paired(dist.size());
    std::vector<U> queue{id};
    dist[id]=0;
    for(size_t p=0;p<queue.size();p++){
        U m=queue[p];Map packed=0;
        for(int i=0;i<N;i++){
            U row=(m>>(N*i))&mask;
            packed|=Map(row)<<(6*i);
            for(int j=0;j<N;j++)if(i!=j){
                U next=m^(row<<(N*j));
                if(dist[next]<0){dist[next]=1+dist[m];queue.push_back(next);}
            }
        }
        Map mt=transpose_map<N>(packed);
        int h=std::max({bound<N>(packed,true),lmc_bound<N>(packed,mt),
                        host_direction<N>(packed),host_direction<N>(mt)});
        base[m]=h;
        while(Saturation<N>(packed).excludes(h)||Saturation<N>(mt).excludes(h))++h;
        paired[m]=h;
        TwoWrites<N> forward(packed),transposed(mt);
#ifdef AUDIT_FACTORED
        assert(forward.possible()==admits_two_fast(forward));
#endif
        while(forward.excludes(h)||transposed.excludes(h)) ++h;
        strength[m]=h;
        assert(h<=dist[m]);
    }
    long pair_exact=0, new_exact=0, new_inside=0;
    int exact=0,backup=0,both=0,only_temporal=0,only_backup=0,improved=0;
    for(U m:queue){
        int look=base[m];
        if(m!=id){
            int min_child=127;
            for(int i=0;i<N;i++)for(int j=0;j<N;j++)if(i!=j){
                U next=m^(((m>>(N*i))&mask)<<(N*j));
                min_child=std::min(min_child,int(base[next]));
            }
            look=std::max(look,1+min_child);
        }
        assert(look<=dist[m]);
        pair_exact+=paired[m]==dist[m];
        if(strength[m]==dist[m] && paired[m]<dist[m]){
            ++new_exact;new_inside+=look==dist[m];
            if(new_exact==1)std::cerr<<"new pair-residual witness packed="<<m<<" old="<<int(paired[m])<<" look="<<look<<" exact="<<int(dist[m])<<std::endl;
        }
        exact+=base[m]==dist[m];backup+=look==dist[m];improved+=strength[m]>base[m];
        if(base[m]==dist[m])continue;
        bool t=strength[m]==dist[m], b=look==dist[m];
        both+=t&&b;only_temporal+=t&&!b;only_backup+=b&&!t;
        if(t&&!b&&only_temporal==1)std::cerr<<"witness width="<<N<<" packed="<<m<<" base="<<int(base[m])<<" backup="<<look<<" exact="<<int(dist[m])<<std::endl;
    }
    std::cerr<<"width="<<N<<" paired_exact="<<pair_exact<<" two_new="<<new_exact<<" overlapping_old_backup="<<new_inside<<std::endl;
    assert(exact==(N==4?17107:3677893) && backup==(N==4?19655:5936203));
    std::cout<<"{\"width\":"<<N<<",\"states\":"<<queue.size()<<",\"base_exact\":"<<exact
             <<",\"backup_exact\":"<<backup<<",\"both_new\":"<<both<<",\"candidate_only\":"<<only_temporal
             <<",\"backup_only\":"<<only_backup<<",\"strict_candidate\":"<<improved<<",\"seconds\":"
             <<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"}"<<std::endl;
}
int main(){run<4>();run<5>();}
