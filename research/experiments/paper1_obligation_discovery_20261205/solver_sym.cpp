#include <algorithm>
#include <vector>
#include <unordered_map>
#include <thread>
#include <atomic>
#include <mutex>
#include <fstream>
#include <iostream>
#include <sstream>
#include <chrono>
#include <cassert>
#include <cstdlib>
#include "obligation.hpp"
#include "symmetric_projected.hpp"
using Clock=std::chrono::steady_clock;
template<int N> Map apply(Map m,int g){return m^(Map(row<N>(m,g/N))<<(N*(g%N)));}
struct Root{int n;std::string id;Map m;std::vector<int> upper;};
struct Entry{uint8_t d,g;};
template<int N> struct Radius{
 std::unordered_map<Map,Entry> table;
 Radius(){std::vector<Map> q={identity<N>()};table.emplace(q[0],Entry{0,0});table.reserve(2000000);
 for(size_t i=0;i<q.size();i++){Map m=q[i];auto d=table.at(m).d;if(d>=4)continue;
   for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){int g=N*a+b;Map x=apply<N>(m,g);if(table.emplace(x,Entry{uint8_t(d+1),uint8_t(g)}).second)q.push_back(x);}}
 }
};
template<int N,int K> struct FastProjection{
 struct T{std::array<unsigned,1<<N> lut;std::array<int,N> rr;};
 std::vector<T> ts;
 SymmetricPDB<N,K> db;
 FastProjection(){for(int m=0;m<(1<<N);m++)if(__builtin_popcount((unsigned)m)==K){
 T t;int r=0;for(int i=0;i<N;i++)if(m&(1<<i))t.rr[r++]=i;for(int i=0;i<N;i++)if(!(m&(1<<i)))t.rr[r++]=i;
 for(int i=0;i<(1<<N);i++){int x=0;for(int j=0;j<K;j++)x|=(i>>t.rr[j]&1)<<j;t.lut[i]=x;}ts.push_back(t);}
 // retain queue only for audit; accounting reports it explicitly
 }
 bool exceeds(Map m,int cap) const {
  int rows[N];for(int i=0;i<N;i++)rows[i]=row<N>(m,i);
  for(auto &t:ts){unsigned p=0;for(int i=0;i<N;i++)p|=t.lut[rows[t.rr[i]]]<<(K*i);int d=db.get(p);assert(d>=0);if(d>cap)return true;}
  return false;
 }
 int bound(Map m) const {
  int v=0,r[N];for(int i=0;i<N;i++)r[i]=row<N>(m,i);for(auto &t:ts){unsigned p=0;for(int i=0;i<N;i++)p|=t.lut[r[t.rr[i]]]<<(K*i);int d=db.get(p);assert(d>=0);v=std::max(v,d);}return v;
 }
};
template<int N,int K> struct Search{
 const Radius<N>&rad;
 const FastProjection<N,K>&db;
 int mode;
 uint64_t nodes=0,bound_calls=0,pdb_calls=0,temporal_calls=0,prunes=0,cache_hits=0,ball_hits=0;
 uint64_t node_cap=5000000;
 double seconds=8;
 Clock::time_point start;
 bool timeout=false;
 std::unordered_map<Map,uint8_t> no;
 std::vector<int> path;
 Search(const Radius<N>&r,const FastProjection<N,K>&d,int m):rad(r),db(d),mode(m){}
 bool check(Map m,int cap){
   ++bound_calls;
   if(mode!=1){
    auto mt=transpose<N>(m);
    Oblig<N> a(m),b(mt);
    if(a.old()>cap||b.old()>cap)return true;
    auto im=invert<N>(m);
    if(bfjlmc<N>(m,mt,im)>cap)return true;
    if(mode==3){++temporal_calls;if(!a.possible(cap-a.r())||!b.possible(cap-b.r()))return true;}
   }
   if(mode>=1){++pdb_calls;if(db.exceeds(m,cap)||db.exceeds(transpose<N>(m),cap))return true;}
   return false;
 }
 bool dfs(Map m,int cap){
  ++nodes;
  if(nodes>node_cap || ((nodes&1023)==0 && std::chrono::duration<double>(Clock::now()-start).count()>seconds)){timeout=true;return false;}
  auto it=rad.table.find(m);if(it!=rad.table.end()){
   ++ball_hits;if(it->second.d>cap)return false;
   while(m!=identity<N>()){int g=rad.table.at(m).g;path.push_back(g);m=apply<N>(m,g);}return true;
  }
  if(cap<=4)return false;
  auto old=no.find(m);if(old!=no.end()&&old->second>=cap){++cache_hits;return false;}
  if(check(m,cap)){++prunes;return false;}
  for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){int g=N*a+b;path.push_back(g);if(dfs(apply<N>(m,g),cap-1))return true;path.pop_back();if(timeout)return false;}
  if(no.size()<1000000){auto it=no.find(m);if(it==no.end())no.emplace(m,cap);else it->second=std::max((int)it->second,cap);}return false;
 }
 std::string solve(const Root&r){
  start=Clock::now();int hi=r.upper.size(),lo=0;std::vector<int>w=r.upper;
  // exact shortest-path certificates require every shorter length to be exhausted.
  while(lo<hi&&check(r.m,lo))++lo;
  int initial=lo;
  for(;lo<hi;lo++){
   path.clear();if(dfs(r.m,lo)){w=path;hi=w.size();assert(hi==lo);break;}
   if(timeout)break;
  }
  Map m=r.m;for(int g:w)m=apply<N>(m,g);assert(m==identity<N>());
  double elapsed=std::chrono::duration<double>(Clock::now()-start).count();
  std::ostringstream s;s<<"{\"n\":"<<N<<",\"k\":"<<K<<",\"root\":\""<<r.id<<"\",\"mode\":"<<mode<<",\"initial\":"<<initial<<",\"lower\":"<<lo<<",\"upper\":"<<hi<<",\"certified\":"<<(lo==hi)<<",\"seconds\":"<<elapsed<<",\"nodes\":"<<nodes<<",\"bound_calls\":"<<bound_calls<<",\"pdb_calls\":"<<pdb_calls<<",\"temporal_calls\":"<<temporal_calls<<",\"prunes\":"<<prunes<<",\"cache_hits\":"<<cache_hits<<",\"ball_hits\":"<<ball_hits<<",\"witness\":[";
 for(size_t i=0;i<w.size();i++)s<<(i?",":"")<<w[i];s<<"]}";return s.str();
 }
};
template<int N,int K> void run(std::vector<Root>&roots,int workers,int quick){
 auto st=Clock::now();Radius<N>rad;double t1=std::chrono::duration<double>(Clock::now()-st).count();st=Clock::now();FastProjection<N,K> db;double t2=std::chrono::duration<double>(Clock::now()-st).count();
 std::cout<<"{\"setup\":true,\"n\":"<<N<<",\"k\":"<<K<<",\"radius\":"<<rad.table.size()<<",\"radius_seconds\":"<<t1<<",\"pdb_bytes\":"<<db.db.dist.size()<<",\"orbits\":"<<db.db.queue.size()<<",\"pdb_seconds\":"<<t2<<"}"<<std::endl;
 std::vector<std::pair<int,int>> jobs;for(int j=0;j<(int)roots.size();j++)if(roots[j].n==N)for(int k=0;k<4;k++)jobs.emplace_back(j,(k+j)%4);
 std::atomic<int> idx{0};std::mutex m;
 auto work=[&](){while(true){int i=idx.fetch_add(1);if(i>=(int)jobs.size())break;auto [j,k]=jobs[i];Search<N,K> s(rad,db,k);if(quick){s.node_cap=50000;s.seconds=.1;}std::string r=s.solve(roots[j]);std::lock_guard<std::mutex>g(m);std::cout<<r<<std::endl;}};
 std::vector<std::thread>ts;for(int i=0;i<workers;i++)ts.emplace_back(work);for(auto&t:ts)t.join();
}
int main(int argc,char**argv){
 std::ifstream f("roots.txt");std::vector<Root>rs;Root r;int s;
 while(f>>r.n>>r.id>>r.m>>s){r.upper.resize(s);for(int&g:r.upper)f>>g;rs.push_back(r);}assert(rs.size()==144);
 int n=argc>1?atoi(argv[1]):6,w=argc>2?atoi(argv[2]):1,quick=argc>3?atoi(argv[3]):0;
 if(n==6)run<6,4>(rs,w,quick);else if(n==7)run<7,4>(rs,w,quick);else if(n==8)run<8,4>(rs,w,quick);
}
