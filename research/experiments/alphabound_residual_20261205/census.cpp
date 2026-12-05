#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using Map = uint64_t;
#include "../selection_safe_prune/bound.hpp"
#include "../selection_safe_prune/lmc.hpp"
#include "host.hpp"
using U = uint32_t;
template<int N> using Rows = std::array<unsigned,N>;

template<int N> U span(const Rows<N>& a,int begin,int end) {
    unsigned words[32]={0},count=1;
    for(int i=begin;i<end;i++,count*=2)
        for(unsigned j=0;j<count;j++) words[count+j]=words[j]^a[i];
    U mask=0;
    for(unsigned j=0;j<count;j++) mask |= U(1)<<words[j];
    return mask;
}
struct CutValue {int cost, rank;};
template<int N> struct Cut {
    int split;
    std::unordered_map<Map,CutValue> table;
    Map key(const Rows<N>& rows) const {
        return span<N>(rows,0,split) | (Map(span<N>(rows,split,N))<<32);
    }
    explicit Cut(int s):split(s) {
        Rows<N> id{};
        for(int i=0;i<N;i++) id[i]=1u<<i;
        Map home=key(id);
        std::vector<Rows<N>> queue{id};
        table.emplace(home,CutValue{0,0});
        for(size_t p=0;p<queue.size();p++){
            auto rows=queue[p]; int next=table.at(key(rows)).cost+1;
            for(int side=0;side<2;side++){
                int begin=side?s:0, end=side?N:s;
                int other=side?0:s, stop=side?s:N;
                U sources=span<N>(rows,begin,end)&~U(1);
                for(;sources;sources&=sources-1){
                    int x=__builtin_ctz(sources);
                    for(int mask=1;mask<(1<<(stop-other));mask++){
                        auto a=rows;
                        for(int j=other;j<stop;j++) if(mask&(1<<(j-other))) a[j]^=x;
                        Map k=key(a);
                        int left=__builtin_popcount(U(k&home));
                        int right=__builtin_popcount(U((k&home)>>32));
                        int rank=N-__builtin_ctz(left)-__builtin_ctz(right);
                        if(table.emplace(k,CutValue{next,rank}).second) queue.push_back(a);
                    }
                }
            }
        }
    }
};
template<int N> void census(bool line) {
    auto start=std::chrono::steady_clock::now();
    U id=0;
    for(int i=0;i<N;i++) id |= U(1)<<(i*(N+1));
    std::vector<int8_t> dist(1u<<(N*N),-1);
    std::vector<U> queue{id};dist[id]=0;
    std::vector<Cut<N>> cuts;
    if(line) for(int i=1;i<N;i++) cuts.emplace_back(i);
    long base_exact=0,new_exact=0,strict=0,rank_exact=0;
    for(size_t p=0;p<queue.size();p++){
        U m=queue[p]; int d=dist[m]; Map packed=0; Rows<N> rows;
        for(int i=0;i<N;i++){
            rows[i]=(m>>(i*N))&((1u<<N)-1);packed|=Map(rows[i])<<(6*i);
            for(int j=0;j<N;j++) if(i!=j && (!line || std::abs(i-j)==1)){
                U child=m^(rows[i]<<(N*j));
                if(dist[child]<0){dist[child]=d+1;queue.push_back(child);}
            }
        }
        Map mt=transpose_map<N>(packed);
        int base=std::max(bound<N>(packed,true),lmc_bound<N>(packed,mt));
        int before=base,after,rank=0;
        if(line){
            int cost=0;
            for(auto& c:cuts){
                CutValue v=c.table.at(c.key(rows));cost+=v.cost;rank+=v.rank;
            }
            before=std::max(before,rank);after=std::max(before,cost);
        }else{
            after=std::max({before,host_direction<N>(packed),host_direction<N>(mt)});
        }
        assert(after<=d);
        if(!new_exact && after==d && before<d)
            std::cerr<<"witness "<<N<<" line="<<line<<" packed6="<<packed<<" exact="<<d<<" before="<<before<<"\n";
        base_exact+=before==d;new_exact+=(after==d && before<d);strict+=after>before;
        rank_exact+=rank==d;
    }
    assert(queue.size()==(N==4?20160:9999360));
    if(!line) assert(base_exact==(N==4?15844:3300218));
    std::cout<<"width="<<N<<" line="<<line<<" states="<<queue.size()<<" baseline_exact="<<base_exact
             <<" new_exact="<<new_exact<<" strict="<<strict<<" rank_alone_exact="<<(line?rank_exact:-1)
             <<" seconds="<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<" cut_states=";
    for(auto& c:cuts) std::cout<<c.table.size()<<",";
    std::cout<<std::endl;
}
int main(int argc,char** argv){
    if(argc!=2) return 2;
    bool line=std::string(argv[1])=="line";
    census<4>(line);census<5>(line);
}
