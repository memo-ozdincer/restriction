#include <array>
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <cassert>
#include <chrono>
using Map=uint64_t;
#include "../selection_safe_prune/bound.hpp"
#include "../selection_safe_prune/lmc.hpp"
template<int N> int rank_block(Map p,unsigned rows,unsigned cols){
 unsigned basis[N]={};int rank=0;
 for(int i=0;i<N;i++)if(rows>>i&1){
  unsigned x=((p>>(6*i))&63)&cols;
  while(x){int j=__builtin_ctz(x);if(basis[j])x^=basis[j];else{basis[j]=x;rank++;break;}}
 }
 return rank;
}
template<int N> void run(){
 using U=uint32_t;U id=0;for(int i=0;i<N;i++)id|=1u<<(i*(N+1));
 std::vector<int8_t>d(1u<<(N*N),-1); std::vector<U>q={id};d[id]=0;constexpr unsigned mask=(1<<N)-1;
 long long tight[4]={},gap[4]={},strict=0,extra=0;Map witness=0;int w[5]={};
 auto start=std::chrono::steady_clock::now();
 for(size_t ix=0;ix<q.size();ix++){
  U m=q[ix];for(int i=0;i<N-1;i++)for(int t=0;t<2;t++){int a=i+t,b=i+1-t;U x=m^(((m>>(N*a))&mask)<<(N*b));if(d[x]<0){d[x]=d[m]+1;q.push_back(x);}}
  Map p=0;for(int i=0;i<N;i++)p|=Map((m>>(N*i))&mask)<<(6*i);
  int incoming[N]={};
  for(int i=0;i<N-1;i++){unsigned left=(1u<<(i+1))-1,right=mask^left;incoming[i]+=rank_block<N>(p,left,right);incoming[i+1]+=rank_block<N>(p,right,left);}
  int sum=0,combined=0;
  for(int i=0;i<N;i++){sum+=incoming[i];combined+=std::max(incoming[i],int(((p>>(6*i))&63)!=(1u<<i)));}
  int old=std::max(bound<N>(p,true),lmc_bound<N>(p,transpose_map<N>(p)));
  int vals[4]={old,std::max(old,sum),std::max(old,combined),combined};
  for(int k=0;k<4;k++){assert(vals[k]<=d[m]);tight[k]+=(vals[k]==d[m]);gap[k]+=d[m]-vals[k];}
  strict+=vals[2]>vals[1];extra+=(vals[2]==d[m]&&vals[1]<d[m]);
  if(vals[2]==d[m]&&vals[1]<d[m]&&!witness){witness=p;w[0]=d[m];std::copy(vals,vals+4,w+1);}
 }
 assert(q.size()==(N==4?20160:9999360));
 printf("{\"width\":%d,\"states\":%zu,\"tight\":[%lld,%lld,%lld,%lld],\"gap\":[%lld,%lld,%lld,%lld],\"strict_over_cut\":%lld,\"extra_tight\":%lld,\"witness\":%llu,\"witness_distance_bounds\":[%d,%d,%d,%d,%d],\"seconds\":%.3f}\n",N,q.size(),tight[0],tight[1],tight[2],tight[3],gap[0],gap[1],gap[2],gap[3],strict,extra,(unsigned long long)witness,w[0],w[1],w[2],w[3],w[4],std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count());
}
int main(){run<4>();run<5>();}
