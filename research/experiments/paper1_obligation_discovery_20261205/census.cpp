#include <iostream>
#include <vector>
#include <chrono>
#include <cassert>
#include "obligation.hpp"
template<int N> void run(){
 std::vector<int8_t> dist(1u<<(N*N),-1);
 std::vector<uint32_t> q; q.reserve(N==4?20160:9999360);q.push_back(identity<N>());dist[q[0]]=0;
 long long tight[8]={},viol[8]={},wins[8]={},hist[16]={};int maxgain=0;Map witness=0;
 auto st=std::chrono::steady_clock::now();
 for(size_t j=0;j<q.size();j++){
   uint32_t m=q[j];int d=dist[m];hist[d]++;
   for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){uint32_t k=m^(row<N>(m,a)<<(N*b));if(dist[k]<0){dist[k]=d+1;q.push_back(k);}}
   auto mt=transpose<N>(m), im=invert<N>(m), itm=transpose<N>(im);
   Oblig<N> a(m), b(mt), c(im), e(itm);
   int lmc=bfjlmc<N>(m,mt,im);
   int old=std::max({lmc,a.old(),b.old()});
   int mult=std::max({old,a.multiplicity(),b.multiplicity()});
   int inv=std::max({mult,c.multiplicity(),e.multiplicity()});
   // evaluate every incremental bound using prior lower bound only, never exact distance.
   auto improve=[&](int lb,const Oblig<N>& ob){int x=lb;while(x<2*ob.r() && !ob.possible(x-ob.r()))++x;return x;};
   int t=mult;
   t=improve(t,a);t=improve(t,b);
   int ti=std::max(t,inv);ti=improve(ti,c);ti=improve(ti,e);
   int vals[]={lmc,std::max(a.old(),b.old()),old,mult,inv,t,ti,std::max({inv,bfjlmc<N>(im,itm,m),ti})};
   for(int i=0;i<8;i++){tight[i]+=vals[i]==d;viol[i]+=vals[i]>d;wins[i]+=vals[i]>old;}
   if(vals[7]-old>maxgain){maxgain=vals[7]-old;witness=m;}
 }
 auto sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-st).count();
 assert(q.size()==(N==4?20160:9999360)); if(N==4)assert(tight[2]==15844);if(N==5)assert(tight[2]==3300218);
 std::cout<<"{\"n\":"<<N<<",\"states\":"<<q.size()<<",\"seconds\":"<<sec<<",\"tight\":[";for(int i=0;i<8;i++)std::cout<<(i?",":"")<<tight[i];
 std::cout<<"],\"violations\":[";for(int i=0;i<8;i++)std::cout<<(i?",":"")<<viol[i];
 std::cout<<"],\"stronger_than_combined\":[";for(int i=0;i<8;i++)std::cout<<(i?",":"")<<wins[i];
 std::cout<<"],\"hist\":[";for(int i=0;i<16;i++)std::cout<<(i?",":"")<<hist[i];
 std::cout<<"],\"max_gain\":"<<maxgain<<",\"witness\":"<<witness<<"}"<<std::endl;
}
int main(){run<4>();run<5>();}
