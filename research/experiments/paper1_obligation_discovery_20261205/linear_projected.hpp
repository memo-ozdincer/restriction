#pragma once
#include "obligation.hpp"
#include <vector>
#include <cassert>
template<int N> struct LPDB{
 static constexpr int K=N-1;
 static constexpr int mask=(1<<K)-1;
 std::array<std::vector<int8_t>,N> dist;
 struct Projector{
  int wt=0;
  std::array<int,N> order;
  std::array<int,1<<N> lut;
  Projector()=default;
  Projector(int w){wt=__builtin_popcount((unsigned)w);int p=__builtin_ctz((unsigned)w),r=0;
  for(int i=0;i<N;i++)if(i!=p&&(w>>i&1))order[r++]=i;
  for(int i=0;i<N;i++)if(!(w>>i&1))order[r++]=i;
  order[r++]=p;assert(r==N);
  for(int row=0;row<(1<<N);row++){
    int x=0;for(int j=0;j<K;j++)x|=(row>>order[j]&1)<<j;
    if(row>>p&1)x^=(1<<(wt-1))-1;lut[row]=x;
  }}
  uint32_t apply(Map m)const{uint32_t v=0;for(int i=0;i<N;i++)v|=lut[row<N>(m,order[i])]<<(K*i);return v;}
 };
 std::array<Projector,(1<<N)> projectors;
 LPDB(){
  for(int s=0;s<N;s++){
   auto &d=dist[s];d.assign(1u<<(N*K),-1);
   uint32_t id=0;for(int i=0;i<K;i++)id|=1u<<(i*(K+1));id|=((1u<<s)-1)<<(K*K);
   std::vector<uint32_t> q={id};d[id]=0;
   for(size_t a=0;a<q.size();a++){uint32_t x=q[a];int dx=d[x];
    for(int i=0;i<N;i++)for(int j=0;j<N;j++)if(i!=j){uint32_t y=x^(((x>>(K*i))&mask)<<(K*j));if(d[y]<0){d[y]=dx+1;q.push_back(y);}}}
   uint64_t expected=1;for(int i=0;i<K;i++)expected*=((1u<<N)-(1u<<i));assert(q.size()==expected);
  }
  for(int w=1;w<(1<<N);w++){projectors[w]=Projector(w);assert(dist[projectors[w].wt-1][projectors[w].apply(identity<N>())]==0);}
 }
 int bound(Map m,int lb=0,bool coord_only=false)const{
  int v=lb;
  for(int w=1;w<(1<<N);w++){auto &p=projectors[w];if(coord_only&&p.wt!=1)continue;int d=dist[p.wt-1][p.apply(m)];assert(d>=0);v=std::max(v,d);}
  return v;
 }
};
