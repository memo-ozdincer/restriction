#include <iostream>
#include <vector>
#include <chrono>
#include <cassert>
#include "projected.hpp"
template<int N> void run(){
 PDB<N,N-1> pdb;
 auto st=std::chrono::steady_clock::now();std::vector<int8_t> dist(1u<<(N*N),-1);
 std::vector<uint32_t> q; q.reserve(N==4?20160:9999360);q.push_back(identity<N>());dist[q[0]]=0;
 long long tight[6]={},viol[6]={},wins[6]={};int maxgain=0;Map witness=0;
 for(size_t j=0;j<q.size();j++){
  uint32_t m=q[j];int d=dist[m];
  for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){uint32_t k=m^(row<N>(m,a)<<(N*b));if(dist[k]<0){dist[k]=d+1;q.push_back(k);}}
  auto mt=transpose<N>(m), im=invert<N>(m), itm=transpose<N>(im);
  Oblig<N> a(m),b(mt);
  int base=std::max({bfjlmc<N>(m,mt,im),a.old(),b.old()});
  int p=pdb.bound(m);int pt=std::max(p,pdb.bound(mt));int pi=std::max({pt,pdb.bound(im),pdb.bound(itm)});
  int values[]={base,p,pt,pi,std::max(base,pt),std::max(base,pi)};
  for(int i=0;i<6;i++){tight[i]+=values[i]==d;viol[i]+=values[i]>d;wins[i]+=values[i]>base;}
  if(values[5]-base>maxgain){maxgain=values[5]-base;witness=m;}
 }
 double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-st).count();
 assert(q.size()==(N==4?20160:9999360));
 std::cout<<"{\"n\":"<<N<<",\"pdb_states\":"<<pdb.queue.size()<<",\"states\":"<<q.size()<<",\"seconds\":"<<sec<<",\"tight\":[";for(int i=0;i<6;i++)std::cout<<(i?",":"")<<tight[i];
 std::cout<<"],\"violations\":[";for(int i=0;i<6;i++)std::cout<<(i?",":"")<<viol[i];
 std::cout<<"],\"stronger_than_combined\":[";for(int i=0;i<6;i++)std::cout<<(i?",":"")<<wins[i];
 std::cout<<"],\"max_gain\":"<<maxgain<<",\"witness\":"<<witness<<"}"<<std::endl;
}
int main(){run<4>();run<5>();}
