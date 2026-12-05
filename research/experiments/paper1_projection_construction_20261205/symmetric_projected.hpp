#pragma once
#include "obligation.hpp"
#include <vector>
#include <cassert>
#include <chrono>
#include <numeric>
template<int N,int K> struct SymmetricPDB{
 static constexpr int mask=(1<<K)-1;
 static constexpr int tailN=N-K;
 static constexpr uint32_t HS=1u<<(K*K),TS=1u<<(K*tailN);
 std::vector<int8_t> dist;
 std::vector<uint32_t> queue;
 std::vector<uint32_t> heads, tails;
 std::vector<uint32_t> headids;
 std::vector<std::vector<uint8_t>> hperms;
 std::vector<std::array<uint8_t,1<<K>> luts;
 std::vector<std::vector<uint32_t>> tailrank;
 uint32_t tailcount=0;
 static uint32_t stail(uint32_t x){
  std::array<int,tailN> v;for(int j=0;j<tailN;j++)v[j]=(x>>(j*K))&mask;
  std::sort(v.begin(),v.end());uint32_t y=0;for(int j=0;j<tailN;j++)y|=v[j]<<(j*K);return y;
 }
 SymmetricPDB(){
  std::array<int,K> p;std::iota(p.begin(),p.end(),0);std::vector<std::array<int,K>> perm;
  do{perm.push_back(p);std::array<uint8_t,1<<K> lut;for(int i=0;i<(1<<K);i++){int y=0;for(int j=0;j<K;j++)y|=(i>>p[j]&1)<<j;lut[i]=y;}luts.push_back(lut);}while(std::next_permutation(p.begin(),p.end()));
  assert(perm.size()<256);
  std::vector<uint32_t> rowrank(TS);
  for(uint32_t t=0;t<TS;t++){auto y=stail(t);if(y==t){rowrank[t]=tails.size();tails.push_back(t);}}
  tailcount=tails.size();
  for(uint32_t t=0;t<TS;t++)rowrank[t]=rowrank[stail(t)];
  for(auto &lut:luts){std::vector<uint32_t>r(TS);for(uint32_t t=0;t<TS;t++){uint32_t x=0;for(int i=0;i<tailN;i++)x|=lut[(t>>(K*i))&mask]<<(K*i);r[t]=rowrank[x];}tailrank.push_back(std::move(r));}
  std::vector<uint32_t> hid(HS,UINT32_MAX);headids.resize(HS);hperms.resize(HS);
  for(uint32_t h=0;h<HS;h++){
   uint32_t best=UINT32_MAX;
   for(int z=0;z<(int)perm.size();z++){
    uint32_t v=0;for(int i=0;i<K;i++)v|=luts[z][(h>>(K*perm[z][i]))&mask]<<(K*i);
    if(v<best){best=v;hperms[h].clear();hperms[h].push_back(z);}else if(v==best)hperms[h].push_back(z);
   }
   if(hid[best]==UINT32_MAX){hid[best]=heads.size();heads.push_back(best);}headids[h]=hid[best];
  }
  assert(uint64_t(heads.size())*tails.size()<UINT32_MAX);
  dist.assign(heads.size()*tails.size(),-1);
  uint32_t pi=0;for(int i=0;i<K;i++)pi|=1u<<(i*(K+1));auto start=index(pi);
  dist[start]=0;queue.push_back(start);
  for(size_t i=0;i<queue.size();i++){
   uint32_t id=queue[i];int d=dist[id];uint32_t x=heads[id/tailcount]|(tails[id%tailcount]<<(K*K));
   assert(index(x)==id);
   for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){
     uint32_t y=x^(((x>>(K*a))&mask)<<(K*b));uint32_t ni=index(y);if(dist[ni]<0){dist[ni]=d+1;queue.push_back(ni);}
   }
  }
 }
 uint32_t index(uint32_t x)const{
  unsigned h=x&(HS-1),t=x>>(K*K),best=UINT32_MAX;
  for(uint8_t z:hperms[h])best=std::min(best,tailrank[z][t]);
  return headids[h]*tailcount+best;
 }
 int get(uint32_t x)const{int d=dist[index(x)];assert(d>=0);return d;}
};
