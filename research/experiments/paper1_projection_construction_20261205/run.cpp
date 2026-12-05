#include <algorithm>
#include <vector>
#include <unordered_map>
#include <unordered_set>
#include <thread>
#include <atomic>
#include <mutex>
#include <fstream>
#include <iostream>
#include <sstream>
#include <chrono>
#include <cassert>
#include <cstdlib>
#include <cmath>
#include <tuple>
#include "obligation.hpp"
#include "symmetric_projected.hpp"
using Clock=std::chrono::steady_clock;
template<int N> Map apply(Map m,int g){return m^(Map(row<N>(m,g/N))<<(N*(g%N)));}
struct Root{int n;std::string id;Map m;std::vector<int> upper;};
std::vector<Root> read(const char* file){std::ifstream f(file);std::vector<Root> rs;Root r;int s;while(f>>r.n>>r.id>>r.m>>s){r.upper.resize(s);for(int&g:r.upper)f>>g;rs.push_back(r);}assert(!rs.empty());return rs;}
struct Entry{uint8_t d,g;};
template<int N> struct Radius{
 std::unordered_map<Map,Entry> table;
 Radius(){std::vector<Map> q={identity<N>()};table.emplace(q[0],Entry{0,0});table.reserve(2000000);
 for(size_t i=0;i<q.size();i++){Map m=q[i];auto d=table.at(m).d;if(d>=4)continue;
   for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){int g=N*a+b;Map x=apply<N>(m,g);if(table.emplace(x,Entry{uint8_t(d+1),uint8_t(g)}).second)q.push_back(x);}}
 }
};
template<int N> int structural(Map m){auto mt=transpose<N>(m),im=invert<N>(m);Oblig<N>a(m),b(mt);return std::max({a.old(),b.old(),bfjlmc<N>(m,mt,im)});}
constexpr int F=7;
struct Regress{
 double ata[F][F]={},aty[F]={},w[F]={};uint64_t observations=0;
 void add(const std::array<double,F>&x,double y){++observations;for(int i=0;i<F;i++){aty[i]+=x[i]*y;for(int j=0;j<F;j++)ata[i][j]+=x[i]*x[j];}}
 void fit(){double a[F][F+1];for(int i=0;i<F;i++){for(int j=0;j<F;j++)a[i][j]=ata[i][j]+(i==j?.001:0);a[i][F]=aty[i];}
 for(int i=0;i<F;i++){int p=i;for(int j=i+1;j<F;j++)if(std::abs(a[j][i])>std::abs(a[p][i]))p=j;for(int j=i;j<=F;j++)std::swap(a[p][j],a[i][j]);double z=a[i][i];assert(std::abs(z)>1e-15);for(int j=i;j<=F;j++)a[i][j]/=z;for(int r=0;r<F;r++)if(r!=i){z=a[r][i];for(int j=i;j<=F;j++)a[r][j]-=z*a[i][j];}}
 for(int i=0;i<F;i++)w[i]=a[i][F];
 }
 double predict(const std::array<double,F>&x)const{double y=0;for(int i=0;i<F;i++)y+=w[i]*x[i];return y;}
};
struct H{int mx=0,sum=0,queries=0;};
template<int N,int K> struct Profile{
 struct T{std::array<unsigned,1<<N> lut;std::array<int,N> rr;};
 std::vector<T> ts;SymmetricPDB<N,K> db;Regress model;uint32_t pi=0;
 Profile(){for(int i=0;i<K;i++)pi|=1u<<(i*(K+1));for(int m=0;m<(1<<N);m++)if(__builtin_popcount((unsigned)m)==K){T t;int r=0;for(int i=0;i<N;i++)if(m&(1<<i))t.rr[r++]=i;for(int i=0;i<N;i++)if(!(m&(1<<i)))t.rr[r++]=i;
 for(int i=0;i<(1<<N);i++){int x=0;for(int j=0;j<K;j++)x|=(i>>t.rr[j]&1)<<j;t.lut[i]=x;}ts.push_back(t);}std::vector<uint32_t>().swap(db.queue);}
 static std::array<double,F> feat(uint32_t x,uint32_t pi){
 uint32_t d=x^pi;int h=__builtin_popcount(d),changed=0,tailchg=0,mw=0,sq=0,zero=0;
 for(int i=0;i<N;i++){int v=(x>>(K*i))&((1<<K)-1),r=__builtin_popcount((unsigned)v);sq+=r*r;mw=std::max(mw,r);zero+=v==0;if((d>>(K*i))&((1<<K)-1)){changed++;tailchg+=i>=K;}}
 return {1.,double(h),double(changed),double(tailchg),double(mw),double(sq),double(zero)};
 }
 uint32_t proj(const int* rows,const T&t)const{uint32_t p=0;for(int i=0;i<N;i++)p|=uint32_t(t.lut[rows[t.rr[i]]])<<(K*i);return p;}
 void train(Map m){for(Map x:{m,transpose<N>(m)}){int r[N];for(int i=0;i<N;i++)r[i]=row<N>(x,i);for(auto &t:ts){auto p=proj(r,t);model.add(feat(p,pi),db.get(p));}}}
 H one(Map m,int kind)const{
 int r[N];for(int i=0;i<N;i++)r[i]=row<N>(m,i);H h;
 auto query=[&](uint32_t p){int d=db.get(p);h.mx=std::max(h.mx,d);h.sum+=d;h.queries++;};
 if(kind==0){for(auto&t:ts)query(proj(r,t));}
 else if(kind==3){for(int i=0;i<4;i++)query(proj(r,ts[i]));}
 else {
  std::array<double,4> scores;std::array<uint32_t,4> chosen{};scores.fill(-1e300);
  for(auto&t:ts){auto p=proj(r,t);double s=kind==1?model.predict(feat(p,pi)):__builtin_popcount(p^pi);
    if(s<=scores[3])continue;int j=3;while(j>0&&s>scores[j-1]){scores[j]=scores[j-1];chosen[j]=chosen[j-1];--j;}scores[j]=s;chosen[j]=p;
  }
  for(auto p:chosen)query(p);
 }
 return h;
 }
 H get(Map m,int kind)const{auto a=one(m,kind),b=one(transpose<N>(m),kind);return {std::max(a.mx,b.mx),a.sum+b.sum,a.queries+b.queries};}
};
struct Node{Map x;int parent,g,score=0,tie=0,ham=0;};
template<int N,int K> struct Beam{
 const Radius<N>&rad;const Profile<N,K>&p;int mode,width;uint64_t proposals=0,unique=0,queries=0,exact_tails=0;
 uint64_t cap=50000;double seconds=1.5;Clock::time_point start;bool stopped=false;int depth_reached=0;
 std::vector<Node> nodes;std::vector<int> incumbent;std::vector<Map> samples;bool collect=false;
 Beam(const Radius<N>&r,const Profile<N,K>&d,int mo,int w,bool c=false):rad(r),p(d),mode(mo),width(w),collect(c){}
 void score(Node& n){
   int st=mode==5?0:structural<N>(n.x);int type=mode==3?1:mode==4?2:0;H h;
   if(mode!=0){h=p.get(n.x,type);queries+=h.queries;}
   n.score=std::max(st,h.mx);n.tie=(mode==2?h.sum:0);n.ham=__builtin_popcountll(n.x^identity<N>());
 }
 bool tail(int index,int depth){
   auto it=rad.table.find(nodes[index].x);if(it==rad.table.end())return false;
   ++exact_tails;if(!incumbent.empty()&&depth+it->second.d>=(int)incumbent.size())return true;
   std::vector<int> ans;int i=index;while(nodes[i].parent>=0){ans.push_back(nodes[i].g);i=nodes[i].parent;}std::reverse(ans.begin(),ans.end());
   Map x=nodes[index].x;while(x!=identity<N>()){int g=rad.table.at(x).g;ans.push_back(g);x=apply<N>(x,g);}
   // special identity root path represented by found flag
   incumbent=std::move(ans);found=true;return true;
 }
 bool found=false;
 std::string solve(const Root&r){
   start=Clock::now();std::unordered_set<Map> seen;seen.insert(r.m);nodes.push_back(Node{r.m,-1,-1});
   std::vector<int>front={0};if(collect)samples.push_back(r.m);
   if(!tail(0,0)){
    for(int depth=1;depth<=24;++depth){
      if(front.empty()||(found&&depth>=(int)incumbent.size()))break;
      depth_reached=depth;std::vector<int> next;
      for(int i:front){
       if(collect&&(i%4==0))samples.push_back(nodes[i].x);
       auto x=nodes[i].x;
       for(int a=0;a<N&&!stopped;a++)for(int b=0;b<N&&!stopped;b++)if(a!=b){
        if(proposals>=cap||((proposals&63)==0&&std::chrono::duration<double>(Clock::now()-start).count()>seconds)){stopped=true;break;}
        ++proposals;int g=N*a+b;Map y=apply<N>(x,g);
        if(!seen.insert(y).second)continue;
        ++unique;int j=nodes.size();nodes.push_back(Node{y,i,g});if(tail(j,depth))continue;
        score(nodes[j]);next.push_back(j);
       }
       if(stopped)break;
      }
      if(stopped)break;
      auto cmp=[&](int a,int b){const Node&x=nodes[a];const Node&y=nodes[b];return std::tie(x.score,x.tie,x.ham,x.x)<std::tie(y.score,y.tie,y.ham,y.x);};
      int k=std::min(width,int(next.size()));std::partial_sort(next.begin(),next.begin()+k,next.end(),cmp);next.resize(k);front.swap(next);
    }
   }
   double elapsed=std::chrono::duration<double>(Clock::now()-start).count();
   if(found){Map m=r.m;for(int g:incumbent)m=apply<N>(m,g);assert(m==identity<N>());}
   std::ostringstream s;s<<"{\"n\":"<<N<<",\"root\":\""<<r.id<<"\",\"mode\":"<<mode<<",\"beam\":"<<width<<",\"found\":"<<found<<",\"cost\":"<<(found?int(incumbent.size()):-1)<<",\"timed_or_cap\":"<<stopped<<",\"depth\":"<<depth_reached<<",\"proposals\":"<<proposals<<",\"unique\":"<<unique<<",\"queries\":"<<queries<<",\"exact_tails\":"<<exact_tails<<",\"seconds\":"<<elapsed<<",\"witness\":[";
   for(size_t j=0;j<incumbent.size();j++)s<<(j?",":"")<<incumbent[j];s<<"]}";return s.str();
 }
};
template<int N,int K> void run(const std::vector<Root>&train,const std::vector<Root>&test,int workers,int quick){
 auto st=Clock::now();Radius<N>rad;double t1=std::chrono::duration<double>(Clock::now()-st).count();st=Clock::now();Profile<N,K>p;double t2=std::chrono::duration<double>(Clock::now()-st).count();
 std::cout<<"{\"setup\":true,\"n\":"<<N<<",\"radius_seconds\":"<<t1<<",\"pdb_seconds\":"<<t2<<",\"pdb_bytes\":"<<p.db.dist.size()<<"}"<<std::endl;
 std::unordered_set<Map> trainset;st=Clock::now();
 int roots=0;for(auto&r:train)if(r.n==N){Beam<N,K>b(rad,p,0,8,true);if(quick)b.cap=1000;b.solve(r);for(auto x:b.samples)trainset.insert(x);if(quick&&++roots>=2)break;}
 auto ordered=std::vector<Map>(trainset.begin(),trainset.end());std::sort(ordered.begin(),ordered.end());for(auto m:ordered)p.train(m);
 p.model.fit();double train_seconds=std::chrono::duration<double>(Clock::now()-st).count();
 std::cout<<"{\"fit\":true,\"n\":"<<N<<",\"train_states\":"<<trainset.size()<<",\"observations\":"<<p.model.observations<<",\"seconds\":"<<train_seconds<<",\"weights\":[";
 for(int i=0;i<F;i++)std::cout<<(i?",":"")<<p.model.w[i];std::cout<<"]}"<<std::endl;
 struct Job{int root,mode,w;};std::vector<Job>jobs;roots=0;
 for(int j=0;j<(int)test.size();j++)if(test[j].n==N){for(int w:{1,8,32})for(int k=0;k<6;k++)jobs.push_back({j,(k+j)%6,w});if(quick&&++roots>=2)break;}
 std::atomic<int>idx{0};std::mutex mu;std::unordered_set<Map>testset;
 auto work=[&](){while(true){int i=idx.fetch_add(1);if(i>=(int)jobs.size())break;auto j=jobs[i];Beam<N,K>b(rad,p,j.mode,j.w,j.mode==0&&j.w==8);if(quick)b.cap=1000;auto res=b.solve(test[j.root]);std::lock_guard<std::mutex>l(mu);std::cout<<res<<std::endl;
    for(auto m:b.samples)if(!trainset.count(m))testset.insert(m);
 }};
 std::vector<std::thread>threads;for(int i=0;i<workers;i++)threads.emplace_back(work);for(auto&t:threads)t.join();
 ordered=std::vector<Map>(testset.begin(),testset.end());std::sort(ordered.begin(),ordered.end());
 // evaluate measured total query acquisition cost, full profile max recall and incremental usefulness.
 std::vector<int> base;for(auto m:ordered)base.push_back(structural<N>(m));
 std::array<std::vector<int>,4> scores;double times[4]={};uint64_t queries[4]={};
 for(int kind=0;kind<4;kind++){st=Clock::now();for(Map m:ordered){auto h=p.get(m,kind);scores[kind].push_back(h.mx);queries[kind]+=h.queries;}times[kind]=std::chrono::duration<double>(Clock::now()-st).count();}
 for(int k=0;k<4;k++){uint64_t recall=0,hard=0,hardRecall=0,improves=0,gap=0;
 for(size_t i=0;i<ordered.size();i++){auto full=scores[0][i],sel=scores[k][i];assert(sel<=full);
   recall+=sel==full;gap+=full-sel;if(full>base[i]){hard++;hardRecall+=sel==full;improves+=sel>base[i];}}
 std::cout<<"{\"selector\":true,\"n\":"<<N<<",\"kind\":"<<k<<",\"states\":"<<ordered.size()<<",\"recall\":"<<recall<<",\"gap_sum\":"<<gap<<",\"hard\":"<<hard<<",\"hard_recall\":"<<hardRecall<<",\"hard_improves\":"<<improves<<",\"seconds\":"<<times[k]<<",\"queries\":"<<queries[k]<<"}"<<std::endl;
 }
}
int main(int argc,char**argv){auto train=read("train_roots.txt"),test=read("roots.txt");int n=argc>1?atoi(argv[1]):7,w=argc>2?atoi(argv[2]):1,q=argc>3?atoi(argv[3]):0;if(n==7)run<7,4>(train,test,w,q);else if(n==8)run<8,4>(train,test,w,q);}
