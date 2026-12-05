#pragma once
#include "obligation.hpp"
#include <vector>
#include <cassert>
template<int N,int K> struct PDB{
 std::vector<int8_t> dist;
 std::vector<uint32_t> queue;
 static constexpr int mask=(1<<K)-1;
 uint32_t start=0;
 PDB(){dist.assign(1u<<(N*K),-1);for(int i=0;i<K;i++)start|=1u<<(i*(K+1));queue.push_back(start);dist[start]=0;
 for(size_t index=0;index<queue.size();index++){uint32_t m=queue[index];int d=dist[m];
 for(int i=0;i<N;i++)for(int j=0;j<N;j++)if(i!=j){uint32_t z=m^(((m>>(K*i))&mask)<<(K*j));if(dist[z]<0){dist[z]=d+1;queue.push_back(z);}}}
 uint64_t expected=1;for(int i=0;i<K;i++)expected*=((1u<<N)-(1u<<i));assert(queue.size()==expected);
 }
 uint32_t project(Map m, int select)const{
   unsigned all=(1u<<N)-1, non=all^select;uint32_t out=0;int iout=0;
   for(unsigned maskrow: {unsigned(select),non})for(unsigned sr=maskrow;sr;sr&=sr-1){int i=__builtin_ctz(sr);unsigned r=row<N>(m,i),a=0,b=0;
      for(unsigned sc=select;sc;sc&=sc-1){int j=__builtin_ctz(sc);a|=((r>>j)&1)<<b++;}out|=a<<(K*iout++);}
   return out;
 }
 int bound(Map m) const {int best=0;
 for(int sel=0;sel<(1<<N);sel++)if(__builtin_popcount((unsigned)sel)==K){int d=dist[project(m,sel)];assert(d>=0);best=std::max(best,d);}
 return best;}
};
