#include <iostream>
#include <vector>
#include <array>
#include <deque>
#include <chrono>
#include <cassert>
#include "projected.hpp"
template<int N,int K> struct Weighted{
 static constexpr int S=1<<N;
 static constexpr int R=1<<(N*K);
 static constexpr int mask=(1<<K)-1;
 struct P{std::array<uint8_t,N>rows{};std::array<uint8_t,S>lut{},cmask{};};
 std::vector<P> projs;
 std::array<std::array<std::array<std::vector<int8_t>,2>,S>,4> db;
 int starts=0;
 Weighted(){
  for(int j=0;j<K;j++)starts|=1<<(j*(K+1));
  for(int m=0;m<S;m++)if(__builtin_popcount((unsigned)m)==K){
   P t;int r=0;for(int i=0;i<N;i++)if(m&(1<<i))t.rows[r++]=i;for(int i=0;i<N;i++)if(!(m&(1<<i)))t.rows[r++]=i;
   for(int i=0;i<S;i++){int x=0,c=0;for(int j=0;j<N;j++){if((i>>t.rows[j])&1){c|=1<<j;if(j<K)x|=1<<j;}}t.lut[i]=x;t.cmask[i]=c;}projs.push_back(t);
  }
 }
 void build(int kind){
 for(int m=1;m<S-1;m++)for(int op=0;op<2;op++){
   auto &d=db[kind][m][op];d.assign(R,127);d[starts]=0;
   std::deque<uint32_t>q={uint32_t(starts)};
   std::array<std::array<int,N>,N> w{};
   for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){
    bool c=m>>a&1,t=m>>b&1;
    int z=kind==0?t:kind==1?c:kind==2?(c!=t):(c&&!t);w[a][b]=z^op;
   }
   while(!q.empty()){uint32_t x=q.front();q.pop_front();int dx=d[x];
    for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){
     int cost=w[a][b];uint32_t y=x^(((x>>(K*a))&mask)<<(K*b));
     if(dx+cost<d[y]){d[y]=dx+cost;if(cost)q.push_back(y);else q.push_front(y);}
    }
   }
 }
 }
 std::array<int,4> bound(Map m)const{
  std::array<int,4> ret{};
  std::vector<uint32_t> pv;pv.reserve(projs.size());
  for(auto &t:projs){uint32_t p=0;for(int i=0;i<N;i++)p|=t.lut[row<N>(m,t.rows[i])]<<(K*i);pv.push_back(p);}
  for(int k=0;k<4;k++)for(int cut=1;cut<S-1;cut++){
    int a=0,b=0;for(int j=0;j<(int)projs.size();j++){
       int q=projs[j].cmask[cut];int d0=db[k][q][0][pv[j]],d1=db[k][q][1][pv[j]];assert(d0<127&&d1<127);a=std::max(a,d0);b=std::max(b,d1);
    }
    ret[k]=std::max(ret[k],a+b);
  }
  return ret;
 }
};
template<int N,int K> void run(int period){
 auto st=std::chrono::steady_clock::now();
 Weighted<N,K> w;for(int k=0;k<4;k++)w.build(k);
 double pre=std::chrono::duration<double>(std::chrono::steady_clock::now()-st).count();
 PDB<N,N-1> pdb;
 std::vector<int8_t> dist(1u<<(N*N),-1);
 std::vector<uint32_t> q;q.reserve(N==4?20160:9999360);q.push_back(identity<N>());dist[q[0]]=0;
 long long tight[6]={},viol[6]={},stronger[6]={};int witness=0,ns=0;st=std::chrono::steady_clock::now();
 for(size_t j=0;j<q.size();j++){
   uint32_t m=q[j];int d=dist[m];
   for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){uint32_t x=m^(row<N>(m,a)<<(N*b));if(dist[x]<0){dist[x]=d+1;q.push_back(x);}}
   if(j%period)continue;
   ns++;
   auto mt=transpose<N>(m),im=invert<N>(m),itm=transpose<N>(im);Oblig<N>a(m),b(mt);
   int old=std::max({bfjlmc<N>(m,mt,im),a.old(),b.old(),pdb.bound(m),pdb.bound(mt),pdb.bound(im),pdb.bound(itm)});
   auto v=w.bound(m);int vals[]={old,v[0],v[1],v[2],v[3],std::max({old,v[0],v[1],v[2],v[3]})};
   for(int k=0;k<6;k++){tight[k]+=vals[k]==d;viol[k]+=vals[k]>d;stronger[k]+=vals[k]>old;}
   if(vals[5]>old&&!witness)witness=m;
 }
 assert(q.size()==(N==4?20160:9999360));
 double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-st).count();
 std::cout<<"{\"n\":"<<N<<",\"k\":"<<K<<",\"period\":"<<period<<",\"count\":"<<ns<<",\"pre_seconds\":"<<pre<<",\"seconds\":"<<sec<<",\"tight\":[";
 for(int k=0;k<6;k++)std::cout<<(k?",":"")<<tight[k];std::cout<<"],\"violations\":[";
 for(int k=0;k<6;k++)std::cout<<(k?",":"")<<viol[k];std::cout<<"],\"stronger\":[";
 for(int k=0;k<6;k++)std::cout<<(k?",":"")<<stronger[k];std::cout<<"],\"witness\":"<<witness<<"}"<<std::endl;
}
int main(int argc,char**argv){int p=argc>1?atoi(argv[1]):10;run<4,3>(1);run<5,3>(p);}
