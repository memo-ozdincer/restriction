#include "linear_projected.hpp"
#include <iostream>
#include <vector>
#include <chrono>
#include <cassert>
template<int N> int rank(Map m){
 int a[N];for(int i=0;i<N;i++)a[i]=row<N>(m,i);int r=0;
 for(int j=0;j<N;j++){int p=r;while(p<N&&!(a[p]&(1<<j)))p++;if(p==N)continue;std::swap(a[p],a[r]);for(int i=r+1;i<N;i++)if(a[i]&(1<<j))a[i]^=a[r];r++;}return r;
}
template<int N> Map mul(Map m,Map a){Map v=0;for(int i=0;i<N;i++){int y=0;for(unsigned b=row<N>(m,i);b;b&=b-1)y^=row<N>(a,__builtin_ctz(b));v|=Map(y)<<(i*N);}return v;}
template<int N> unsigned signature(Map m){Map p=identity<N>();unsigned s=0;for(int j=0;j<4;j++){p=mul<N>(p,m);s=s*(N+1)+rank<N>(p^identity<N>());}return s;}
template<int N> bool holdout(unsigned s){uint32_t h=s+0x9e3779b9U;h^=h>>16;h*=0x7feb352dU;h^=h>>15;h*=0x846ca68bU;h^=h>>16;return h%5==0;}
template<int N> void run(){
 LPDB<N>db;
 std::vector<int8_t> dist(1u<<(N*N),-1);std::vector<uint32_t>q={uint32_t(identity<N>())};dist[q[0]]=0;q.reserve(N==4?20160:9999360);
 long long count[2]={},base_tight[2]={},viol[2]={};long long tight[2][4][1<<N]={},puretight[2][4][1<<N]={},strong[2][4][1<<N]={};
 auto st=std::chrono::steady_clock::now();
 for(size_t j=0;j<q.size();j++){
   Map m=q[j];int d=dist[m];
   for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){uint32_t x=m^(row<N>(m,a)<<(N*b));if(dist[x]<0){dist[x]=d+1;q.push_back(x);}}
   auto mt=transpose<N>(m),im=invert<N>(m),itm=transpose<N>(im);
   Oblig<N> a(m),b(mt);int base=std::max({a.old(),b.old(),bfjlmc<N>(m,mt,im)});
   int split=holdout<N>(signature<N>(m));count[split]++;base_tight[split]+=base==d;
   int v[4][N]={};std::array<Map,4>maps={m,mt,im,itm};
   for(int t=0;t<4;t++)for(int w=1;w<(1<<N);w++){
     auto &p=db.projectors[w];int j=p.wt-1;auto b=db.dist[j][p.apply(maps[t])];v[t][j]=std::max(v[t][j],int(b));
   }
   int single[4][N]={};
   for(int w=0;w<N;w++){single[0][w]=v[0][w];single[1][w]=std::max(v[0][w],v[1][w]);single[2][w]=std::max(v[0][w],v[2][w]);single[3][w]=std::max({v[0][w],v[1][w],v[2][w],v[3][w]});}
   for(int t=0;t<4;t++){
     int bv[1<<N]={};
     for(int w=1;w<(1<<N);w++){int j=__builtin_ctz((unsigned)w);bv[w]=std::max(single[t][j],bv[w&(w-1)]);
       int x=bv[w];int y=std::max(base,x);tight[split][t][w]+=y==d;puretight[split][t][w]+=x==d;strong[split][t][w]+=x>base;viol[split]+=y>d;}
   }
 }
 assert(q.size()==(N==4?20160:9999360));
 std::cout<<"{\"n\":"<<N<<",\"count\":["<<count[0]<<","<<count[1]<<"],\"base\":["<<base_tight[0]<<","<<base_tight[1]<<"],\"viol\":["<<viol[0]<<","<<viol[1]<<"],\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-st).count()<<"}"<<std::endl;
 for(int t=0;t<4;t++)for(int w=1;w<(1<<N);w++){
  std::cout<<"{\"n\":"<<N<<",\"family\":"<<t<<",\"mask\":"<<w<<",\"train_tight\":"<<tight[0][t][w]<<",\"test_tight\":"<<tight[1][t][w]<<",\"pure_train\":"<<puretight[0][t][w]<<",\"pure_test\":"<<puretight[1][t][w]<<",\"strong_train\":"<<strong[0][t][w]<<",\"strong_test\":"<<strong[1][t][w]<<"}"<<std::endl;
 }
}
int main(){run<4>();run<5>();}
