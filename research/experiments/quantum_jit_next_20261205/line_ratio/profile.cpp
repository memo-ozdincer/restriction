#include <tuple>

#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <unordered_set>
#include <vector>
using namespace std;
constexpr int MAXN=10;
using Perm=array<uint8_t,MAXN>;
using State=vector<pair<uint32_t,uint8_t>>;
struct Node{State s;vector<uint8_t> trace;int m;int score, mincost, diversity;};
int n,N,K,B;
vector<Perm> ps;
vector<array<uint32_t,MAXN-1>> relabel;
struct Transition {array<uint32_t,MAXN-1> dest;uint8_t g;};
vector<array<Transition,MAXN-1>> gate;
vector<int> val;
vector<int> fact;
int rankp(const Perm&p){int r=0;for(int i=0;i<n;i++){int c=0;for(int j=i+1;j<n;j++)c+=p[j]<p[i];r+=c*fact[n-i-1];}return r;}
void prep(){
 fact.assign(n+1,1);for(int i=1;i<=n;i++)fact[i]=fact[i-1]*i;N=fact[n];
 Perm p{};for(int i=0;i<n;i++)p[i]=i;
 do{ps.push_back(p);}while(next_permutation(p.begin(),p.begin()+n));
 relabel.resize(N);gate.resize(N);
 for(int i=0;i<N;i++)for(int a=0;a<n-1;a++){
  int l=find(ps[i].begin(),ps[i].begin()+n,a)-ps[i].begin();
  int r=find(ps[i].begin(),ps[i].begin()+n,a+1)-ps[i].begin();
  p=ps[i];swap(p[l],p[r]);relabel[i][a]=rankp(p);if(l>r)swap(l,r);
  int g=r-l-1;gate[i][a].g=g;
  for(int k=0;k<=g;k++){
   p=ps[i];int z=l;
   for(int b=l+1;b<=l+k;b++)p[z++]=ps[i][b];
   p[z++]=ps[i][l];p[z++]=ps[i][r];
   for(int b=l+k+1;b<r;b++)p[z++]=ps[i][b];
   gate[i][a].dest[k]=rankp(p);
  }
 }
 // true fixed-reference adaptive value, exact finite Bellman iteration.
 val.assign(N,0);
 while(true){
  vector<int>w(N);
  for(int i=0;i<N;i++)for(int a=0;a<n-1;a++){
   auto &t=gate[i][a];if(!t.g)continue;int v=100000;for(int j=0;j<=t.g;j++)v=min(v,val[t.dest[j]]);
   w[i]=max(w[i],v+t.g);
  }
  if(w==val)break;val.swap(w);
 }
}
void scores(Node&q){
 int mn=100000,mc=100000;for(auto [p,c]:q.s){mn=min(mn,c+val[p]);mc=min(mc,int(c));}
 q.score=mn-2*q.m;q.mincost=mc-2*q.m;q.diversity=-int(q.s.size());
}
struct Hash{size_t operator()(const State& v)const{size_t h=1469598103934665603ULL;for(auto [a,b]:v){h^=(uint64_t(a)<<8)|b;h*=1099511628211ULL;}return h;}};
int main(int argc,char**argv){
 n=atoi(argv[1]);K=atoi(argv[2]);B=atoi(argv[3]);int depth=atoi(argv[4]);
 prep();vector<vector<Node>> pool(K+1);pool[0].push_back({{{0,0}},{},0,0,0,-1});
 vector<unordered_set<State,Hash>> seen(K+1);seen[0].insert(pool[0][0].s);int best=-1;
 vector<uint8_t>tmp(N,255);vector<uint32_t>touched;touched.reserve(N);
 for(int d=1;d<=depth;d++){
  vector<vector<Node>> nxt(K+1);
  for(int m=0;m<=K;m++)for(const auto& q:pool[m]){
   for(int a=0;a<n-1;a++){
    if(m<K){
     Node z;z.m=m+1;z.trace=q.trace;z.trace.push_back(128+a);z.s.reserve(q.s.size());
     for(auto [p,c]:q.s)z.s.emplace_back(relabel[p][a],c);sort(z.s.begin(),z.s.end());
     if(seen[m+1].insert(z.s).second){scores(z);nxt[m+1].push_back(move(z));}
    }
    Node z;z.m=m;z.trace=q.trace;z.trace.push_back(a);
    for(auto [p,c]:q.s){auto&t=gate[p][a];int next=c+t.g;if(next>2*K)continue;for(int j=0;j<=t.g;j++){auto v=t.dest[j];if(tmp[v]==255)touched.push_back(v);tmp[v]=min(tmp[v],uint8_t(next));}}
    sort(touched.begin(),touched.end());z.s.reserve(touched.size());for(auto v:touched){z.s.emplace_back(v,tmp[v]);tmp[v]=255;}touched.clear();
    scores(z);
    if(z.mincost>0){
     cout<<"FOUND "<<n<<" "<<K<<" "<<m<<" "<<d<<" "<<z.mincost<<"\n";for(auto a:z.trace)cout<<int(a)<<" ";cout<<"\n";return 0;
    }
    if(seen[m].insert(z.s).second)nxt[m].push_back(move(z));
   }
  }
  int total=0;
  for(int m=0;m<=K;m++){
   auto &v=nxt[m];
   auto cmp=[](const Node&a,const Node&b){return tie(a.score,a.mincost,a.diversity)>tie(b.score,b.mincost,b.diversity);};
   sort(v.begin(),v.end(),cmp);if((int)v.size()>B)v.resize(B);
   if(!v.empty()&&v[0].score>best){best=v[0].score;cout<<"best "<<d<<" "<<m<<" "<<best<<" "<<v[0].mincost<<"\n"<<flush;}
   total+=v.size();
  }
  cout<<"depth "<<d<<" active "<<total<<"\n"<<flush;pool.swap(nxt);if(!total)break;
 }
 cout<<"DONE "<<n<<" "<<K<<" "<<B<<" "<<depth<<"\n";return 0;
}
