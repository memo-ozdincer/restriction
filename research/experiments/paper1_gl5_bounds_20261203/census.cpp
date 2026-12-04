#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <chrono>
#include <cassert>
using Map=uint64_t;
#include "../selection_safe_prune/bound.hpp"
#include "../selection_safe_prune/lmc.hpp"
template<int N> void run(){
 using U=uint32_t;
 U id=0;for(int i=0;i<N;i++)id|=U(1)<<(i*(N+1));
 std::vector<int8_t> dist(1u<<(N*N),-1);
 std::vector<U> q;q.reserve(N==4?20160:9999360);q.push_back(id);dist[id]=0;
 const U mask=(1u<<N)-1;long long cnt[4]={},viol=0,hist[16][4][16]={},truehist[16]={};long long strict[3]={},newtight=0;
 bool witness=false;auto start=std::chrono::steady_clock::now();
 for(size_t i=0;i<q.size();i++){
  U m=q[i];int d=dist[m];assert(d<16);
  for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){
   U n=m^(((m>>(N*a))&mask)<<(N*b));
   if(dist[n]<0){dist[n]=d+1;q.push_back(n);}
  }
  Map packed=0;for(int a=0;a<N;a++)packed|=Map((m>>(N*a))&mask)<<(6*a);
  int v[4]={bound<N>(packed,false),bound<N>(packed,true),lmc_bound<N>(packed,transpose_map<N>(packed)),0};v[3]=std::max(v[1],v[2]);
  truehist[d]++;
  for(int k=0;k<4;k++){assert(v[k]>=0&&v[k]<16);hist[d][k][v[k]]++;cnt[k]+=v[k]==d;viol+=v[k]>d;}
  strict[v[1]>v[2]?0:v[1]<v[2]?1:2]++;
  if(v[1]==d&&v[2]<d){newtight++;if(!witness){witness=true;fprintf(stderr,"n=%d witness packed=%llu d=%d LMC=%d missing=%d\n",N,(unsigned long long)packed,d,v[2],v[1]);}}
 }
 assert(q.size()==(N==4?20160:9999360));assert(viol==0);
 if(N==4){assert(cnt[2]==13684&&cnt[3]==15844);}
 double t=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
 printf("{\"width\":%d,\"states\":%zu,\"seconds\":%.6f,\"tight\":[%lld,%lld,%lld,%lld],\"violations\":%lld,\"strict\":[%lld,%lld,%lld],\"newtight\":%lld,\"distance_hist\":[",N,q.size(),t,cnt[0],cnt[1],cnt[2],cnt[3],viol,strict[0],strict[1],strict[2],newtight);
 for(int d=0;d<16;d++)printf("%s%lld",d?",":"",truehist[d]);printf("],\"joint_hist\":[");
 bool first=true;
 for(int d=0;d<16;d++)for(int k=0;k<4;k++)for(int b=0;b<16;b++)if(hist[d][k][b]){printf("%s[%d,%d,%d,%lld]",first?"":",",d,k,b,hist[d][k][b]);first=false;}
 printf("]}\n");fflush(stdout);
}
int main(){run<4>();run<5>();}
