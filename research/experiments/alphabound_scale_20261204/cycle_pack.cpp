#include <algorithm>
#include <chrono>
#include <cmath>
#include <iostream>
#include <queue>
#include <random>
#include <tuple>
#include <vector>
using namespace std;
struct Edge {int u,v,s;double w;};
int main(int argc,char**argv){
 bool sep=argc>1;int n,m,budget;cin>>n>>m>>budget;
 vector<int>x(n);for(auto&z:x)cin>>z;
 vector<Edge> e(m);vector<vector<pair<int,int>>> adj(n);vector<int> bad;
 for(int i=0;i<m;i++){
  auto&z=e[i];cin>>z.u>>z.v>>z.s;z.w=0;if(sep)cin>>z.w;
  if((x[z.u]^x[z.v])==z.s){adj[z.u].push_back({z.v,i});adj[z.v].push_back({z.u,i});}
  else bad.push_back(i);
 }
 auto start=chrono::steady_clock::now();
 auto expired=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count()>budget;};
 cout<<"UNSAT "<<bad.size()<<"\n";
 vector<vector<int>> best;vector<int> seen(n,0),parent(n,-1),pe(n,-1),Q(n),used(m,0);int gen=0;
 auto make_path=[&](int a,int b,int f){vector<int>p{f};while(b!=a){p.push_back(pe[b]);b=parent[b];}return p;};
 if(!sep){
  mt19937 rng(20261204);
  for(int iter=0;iter<6&&!expired();iter++){
   vector<int> order=bad;
   if(iter==1)reverse(order.begin(),order.end());else if(iter>=2)shuffle(order.begin(),order.end(),rng);
   fill(used.begin(),used.end(),0);vector<vector<int>> pack;
   for(int f:order){
    if(expired())break;
    auto [a,b,s,w]=e[f];if(adj[a].size()>adj[b].size())swap(a,b);
    ++gen;seen[a]=gen;int l=0,r=1;Q[0]=a;
    while(l<r&&seen[b]!=gen){
      int u=Q[l++];for(auto [v,i]:adj[u])if(!used[i]&&seen[v]!=gen){seen[v]=gen;parent[v]=u;pe[v]=i;Q[r++]=v;if(v==b)break;}
    }
    if(seen[b]!=gen)continue;
    auto p=make_path(a,b,f);for(int i:p)used[i]=1;pack.push_back(move(p));
   }
   if(pack.size()>best.size())best=move(pack);
   if(best.size()==bad.size())break;
  }
 }else{
   // Shortest satisfied-edge path + one unsatisfied edge is guaranteed odd.
   vector<double>d(n);sort(bad.begin(),bad.end(),[&](int a,int b){return e[a].w<e[b].w;});
   for(int f:bad){
    if(expired())break;
    auto [a,b,s,w]=e[f];if(w>=1.-1e-7)continue;if(adj[a].size()>adj[b].size())swap(a,b);
    ++gen;seen[a]=gen;d[a]=0.;
    using P=pair<double,int>;priority_queue<P,vector<P>,greater<P>>q;q.push({0.,a});
    bool found=false;
    while(!q.empty()){
      auto [dist,u]=q.top();q.pop();if(dist>d[u]+1e-12)continue;if(dist+w>=1.-1e-7)break;
      if(u==b){found=true;break;}
      for(auto [v,i]:adj[u]){
        double nd=dist+max(e[i].w,1e-10);
        if(nd+w>=1.-1e-7)continue;
        if(seen[v]!=gen||nd<d[v]-1e-12){seen[v]=gen;d[v]=nd;pe[v]=i;parent[v]=u;q.push({nd,v});}
      }
    }
    if(found)best.push_back(make_path(a,b,f));
   }
 }
 for(auto&p:best){cout<<p.size();for(auto i:p)cout<<" "<<i;cout<<"\n";}
 cerr<<"cycles "<<best.size()<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
