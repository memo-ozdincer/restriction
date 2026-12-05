#include <cstdlib>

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
#include "bound.hpp"
template<int N> void run(int graph){
 using U=uint32_t;std::array<unsigned,N> adj{};
 for(int i=0;i<N;i++)for(int j=0;j<N;j++)if(i!=j&&(graph==0||abs(i-j)==1||(graph==2&&abs(i-j)==N-1)))adj[i]|=1u<<j;
 U id=0;for(int i=0;i<N;i++)id|=U(1)<<(i*(N+1));
 std::vector<int8_t> dist(1u<<(N*N),-1);std::vector<U> q;q.reserve(N==4?20160:9999360);q.push_back(id);dist[id]=0;
 const U mask=(1u<<N)-1;long long tight[4]={},strict[4]={},gap[4]={},viol[4]={},hist[40]={};Map witness=0;int witnessv[4]={},wd=0;
 auto start=std::chrono::steady_clock::now();
 for(size_t i=0;i<q.size();i++){
  U m=q[i];int d=dist[m];assert(d<40);hist[d]++;
  for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(adj[a]&(1u<<b)){
   U n=m^(((m>>(N*a))&mask)<<(N*b));if(dist[n]<0){dist[n]=d+1;q.push_back(n);}
  }
  Map p=0;for(int a=0;a<N;a++)p|=Map((m>>(N*a))&mask)<<(6*a);
  Map inv=inverse_map<N>(p),pt=transpose_map<N>(p),it=transpose_map<N>(inv);
  int old=std::max(bound<N>(p,true),lmc_bound<N>(p,pt)),orb=std::max(old,std::max(bound<N>(inv,true),lmc_bound<N>(inv,it)));
  int causal=std::max(orb,extra_bound<N>(p,adj)),all=std::max({causal,extra_bound<N>(pt,adj),extra_bound<N>(inv,adj),extra_bound<N>(it,adj)});
  int vals[4]={old,orb,causal,all};
  for(int k=0;k<4;k++){if(vals[k]>d){fprintf(stderr,"VIOLATION N%d graph%d p%llu d%d b%d arm%d\n",N,graph,(unsigned long long)p,d,vals[k],k);return;}tight[k]+=vals[k]==d;strict[k]+=vals[k]>old;gap[k]+=d-vals[k];}
  if(all==d&&orb<d&&!witness){witness=p;wd=d;std::copy(vals,vals+4,witnessv);}
 }
 assert(q.size()==(N==4?20160:9999360));
 printf("{\"width\":%d,\"graph\":%d,\"states\":%zu,\"tight\":[%lld,%lld,%lld,%lld],\"strict\":[%lld,%lld,%lld,%lld],\"gap\":[%lld,%lld,%lld,%lld],\"witness\":%llu,\"witness_distance\":%d,\"witness_bounds\":[%d,%d,%d,%d],\"seconds\":%.3f}\n",N,graph,q.size(),tight[0],tight[1],tight[2],tight[3],strict[0],strict[1],strict[2],strict[3],gap[0],gap[1],gap[2],gap[3],(unsigned long long)witness,wd,witnessv[0],witnessv[1],witnessv[2],witnessv[3],std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count());
}
int main(int argc,char**argv){int n=atoi(argv[1]),g=atoi(argv[2]);if(n==4)run<4>(g);else run<5>(g);}
