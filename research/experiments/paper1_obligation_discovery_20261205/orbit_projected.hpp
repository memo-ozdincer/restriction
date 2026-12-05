#pragma once
#include "obligation.hpp"
#include <vector>
#include <cassert>
#include <chrono>
#include <numeric>
template<int N,int K> struct OrbitPDB{
 static constexpr int mask=(1<<K)-1, tailN=N-K;
 static constexpr uint32_t HS=1u<<(K*K),TS=1u<<(K*tailN);
 std::vector<int8_t> dist;
 std::vector<uint32_t> queue, heads, tails,headids;
 std::vector<uint8_t> transform;
 std::vector<std::vector<uint8_t>> stabilizers;
 std::vector<std::array<uint8_t,1<<K>> luts;
 std::vector<std::vector<uint32_t>> tailrank;
 uint32_t tailcount=0;
 static uint32_t stail(uint32_t x){
  std::array<int,tailN> v;for(int j=0;j<tailN;j++)v[j]=(x>>(j*K))&mask;
  std::sort(v.begin(),v.end());uint32_t y=0;for(int j=0;j<tailN;j++)y|=uint32_t(v[j])<<(j*K);return y;
 }
 OrbitPDB(){
  std::array<int,K> p;std::iota(p.begin(),p.end(),0);std::vector<std::array<int,K>> perm;
  do{perm.push_back(p);std::array<uint8_t,1<<K> lut;for(int i=0;i<(1<<K);i++){int y=0;for(int j=0;j<K;j++)y|=(i>>p[j]&1)<<j;lut[i]=y;}luts.push_back(lut);}while(std::next_permutation(p.begin(),p.end()));
  assert(perm.size()<256);
  std::vector<int> inverse;for(auto&p:perm){std::array<int,K> q;for(int i=0;i<K;i++)q[p[i]]=i;auto it=std::find(perm.begin(),perm.end(),q);assert(it!=perm.end());inverse.push_back(it-perm.begin());}
  std::vector<uint32_t> rowrank(TS);
  for(uint32_t t=0;t<TS;t++){auto y=stail(t);if(y==t){rowrank[t]=tails.size();tails.push_back(t);}}
  tailcount=tails.size();
  for(uint32_t t=0;t<TS;t++)rowrank[t]=rowrank[stail(t)];
  for(auto &lut:luts){std::vector<uint32_t>r(TS);for(uint32_t t=0;t<TS;t++){uint32_t x=0;for(int i=0;i<tailN;i++)x|=uint32_t(lut[(t>>(K*i))&mask])<<(K*i);r[t]=rowrank[x];}tailrank.push_back(std::move(r));}
  headids.assign(HS,UINT32_MAX);transform.resize(HS);
  for(uint32_t h=0;h<HS;h++)if(headids[h]==UINT32_MAX){
   uint32_t id=heads.size();heads.push_back(h);stabilizers.push_back({});
   auto &stab=stabilizers.back();
   for(int z=0;z<(int)perm.size();z++){
    uint32_t v=0;for(int i=0;i<K;i++)v|=uint32_t(luts[z][(h>>(K*perm[z][i]))&mask])<<(K*i);
    assert(v>=h);if(v==h)stab.push_back(z);
    assert(headids[v]==UINT32_MAX||headids[v]==id);headids[v]=id;transform[v]=inverse[z];
   }
  }
  assert(uint64_t(heads.size())*tails.size()<UINT32_MAX);
  dist.assign(heads.size()*tails.size(),-1);
  uint32_t pi=0;for(int i=0;i<K;i++)pi|=1u<<(i*(K+1));auto start=index(pi);
  dist[start]=0;queue.push_back(start);
  for(size_t i=0;i<queue.size();i++){
   uint32_t id=queue[i];int d=dist[id];uint64_t x=uint64_t(heads[id/tailcount])|(uint64_t(tails[id%tailcount])<<(K*K));
   assert(index(x)==id);
   for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){
     uint64_t y=x^(((x>>(K*a))&mask)<<(K*b));uint32_t ni=index(y);if(dist[ni]<0){dist[ni]=d+1;queue.push_back(ni);}
   }
  }
  // Exact independent accounting of full rank rectangular labeled population via orbit-stabilizer.
  auto fac=[](int a){int r=1;for(int j=1;j<=a;j++)r*=j;return r;};
  uint64_t total=0;for(uint32_t z:queue){int h=z/tailcount,t=z%tailcount;int stabilizer=0,mult=1;
   for(auto perm:stabilizers[h])stabilizer+=tailrank[perm][tails[t]]==uint32_t(t);
   for(int a=0;a<tailN;){int b=a+1;while(b<tailN&&((tails[t]>>(K*a))&mask)==((tails[t]>>(K*b))&mask))b++;mult*=fac(b-a);a=b;}
   int group=fac(K)*fac(tailN);assert(stabilizer>0&&group%(stabilizer*mult)==0);total+=group/(stabilizer*mult);
  }
  uint64_t expected=1;for(int i=0;i<K;i++)expected*=((1u<<N)-(1u<<i));assert(total==expected);
 }
 uint32_t index(uint64_t x)const{
  unsigned h=x&(HS-1),t=x>>(K*K);
  uint32_t id=headids[h],r=tailrank[transform[h]][t],best=r;
  if(stabilizers[id].size()>1){auto raw=tails[r];for(uint8_t z:stabilizers[id])best=std::min(best,tailrank[z][raw]);}
  return id*tailcount+best;
 }
 int get(uint64_t x)const{int d=dist[index(x)];assert(d>=0);return d;}
};
