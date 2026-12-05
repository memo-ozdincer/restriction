#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <chrono>
#include <cassert>
using Map=uint64_t;
#include "../../selection_safe_prune/bound.hpp"
#include "../../selection_safe_prune/lmc.hpp"
template<int N> void run(){
 using U=uint32_t;constexpr U mask=(1u<<N)-1;
 U id=0;for(int i=0;i<N;i++)id|=U(1)<<(i*(N+1));
 std::vector<int8_t> dist(1u<<(N*N),-1),all(1u<<(N*N),0),coord(1u<<(N*N),0);
 std::vector<U> q;q.reserve(N==4?20160:9999360);q.push_back(id);dist[id]=0;
 auto start=std::chrono::steady_clock::now();
 for(size_t i=0;i<q.size();i++){
  U m=q[i];for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){
   U x=m^(((m>>(N*a))&mask)<<(N*b));if(dist[x]<0){dist[x]=dist[m]+1;q.push_back(x);}
  }
 }
 assert(q.size()==(N==4?20160:9999360));
 std::vector<uint8_t> minv(1u<<(N*(N-1)));
 std::vector<U> key(q.size());
 for(U w=1;w<=mask;w++){
  int p=__builtin_ctz(w);unsigned lut[1u<<N]={};
  for(U row=0;row<=mask;row++){
   U z=0;int k=0;
   for(int j=0;j<N;j++)if(j!=p){z|=(((row>>j)&1)^(((w>>j)&1)&((row>>p)&1)))<<k++;}
   lut[row]=z;
  }
  std::fill(minv.begin(),minv.end(),127);
  for(size_t i=0;i<q.size();i++){U m=q[i],z=0;for(int a=0;a<N;a++)z|=lut[(m>>(N*a))&mask]<<((N-1)*a);key[i]=z;minv[z]=std::min(minv[z],uint8_t(dist[m]));}
  for(size_t i=0;i<q.size();i++){U m=q[i];int v=minv[key[i]];all[m]=std::max(all[m],int8_t(v));if(!(w&(w-1)))coord[m]=std::max(coord[m],int8_t(v));}
 }
 std::vector<int8_t> h(1u<<(N*N),-1),h1(1u<<(N*N),-1),h2(1u<<(N*N),-1);
 FILE* hard=fopen(N==4?"hard4.txt":"hard5.txt","w");
 long long tight[5]={},gap[5]={},hist[16][16]={},resid[16]={};std::array<U,16>witness{};int maxgap=0;
 for(U m:q){
  Map p=0;U mt=0;for(int a=0;a<N;a++){p|=Map((m>>(N*a))&mask)<<(6*a);for(int j=0;j<N;j++)mt|=((m>>(N*a+j))&1u)<<(N*j+a);}
  int d=dist[m],b=std::max(bound<N>(p,true),lmc_bound<N>(p,transpose_map<N>(p)));
  int v[5]={b,coord[m],all[m],std::max(all[m],all[mt]),std::max({b,int(all[m]),int(all[mt])})};
  for(int k=0;k<5;k++){assert(v[k]<=d);tight[k]+=v[k]==d;gap[k]+=d-v[k];}
  int g=d-v[4];h[m]=v[4];if(g>=2)fprintf(hard,"%u %d %d %d %d\n",m,d,v[0],v[3],v[4]);hist[d][v[4]]++;resid[g]++;
  if(g&&!witness[g])witness[g]=m;maxgap=std::max(maxgap,g);
 }
 fclose(hard);
 auto close=[&](const std::vector<int8_t>& src,std::vector<int8_t>& dst){
   long long nt=0,gap=0;int maxgap=0;
   for(U m:q){int v=0;if(m!=id){v=127;for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){U x=m^(((m>>(N*a))&mask)<<(N*b));v=std::min(v,1+src[x]);}v=std::max(v,int(src[m]));}assert(v<=dist[m]);dst[m]=v;nt+=v==dist[m];gap+=dist[m]-v;maxgap=std::max(maxgap,int(dist[m])-v);}
   printf("{\"width\":%d,\"closure_tight\":%lld,\"closure_gap\":%lld,\"maxgap\":%d}\n",N,nt,gap,maxgap);
 };
 close(h,h1);close(h1,h2);
 printf("{\"n\":%d,\"states\":%zu,\"tight\":[%lld,%lld,%lld,%lld,%lld],\"gap\":[%lld,%lld,%lld,%lld,%lld],\"maxgap\":%d,\"residual\":[",N,q.size(),tight[0],tight[1],tight[2],tight[3],tight[4],gap[0],gap[1],gap[2],gap[3],gap[4],maxgap);
 for(int i=0;i<=maxgap;i++)printf("%s%lld",i?",":"",resid[i]);printf("],\"witness\":[");for(int i=0;i<=maxgap;i++)printf("%s%u",i?",":"",witness[i]);printf("],\"joint\":[");bool first=true;for(int a=0;a<16;a++)for(int b=0;b<16;b++)if(hist[a][b]){printf("%s[%d,%d,%lld]",first?"":",",a,b,hist[a][b]);first=false;}printf("],\"seconds\":%.3f}\n",std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count());
}
int main(){run<4>();run<5>();}
