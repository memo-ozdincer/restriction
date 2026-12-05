#include <algorithm>
#include <chrono>
#include <deque>
#include <iostream>
#include <vector>
using namespace std;
struct E{int u,v,s;};
int main(){
 int n,m,budget;cin>>n>>m>>budget;vector<int>x(n);for(auto&z:x)cin>>z;
 vector<E>edges(m);vector<vector<pair<int,int>>>adj(n);
 vector<int>gain(n,0);
 for(int i=0;i<m;i++){auto&z=edges[i];cin>>z.u>>z.v>>z.s;adj[z.u].push_back({z.v,i});adj[z.v].push_back({z.u,i});int q=((x[z.u]^x[z.v])!=z.s)?1:-1;gain[z.u]+=q;gain[z.v]+=q;}
 auto start=chrono::steady_clock::now();auto expired=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count()>budget;};
 long long flips=0;auto flip=[&](int u){
  for(auto[v,i]:adj[u]){
   int old=((x[u]^x[v])!=edges[i].s)?1:-1;gain[v]-=2*old;gain[u]-=2*old;
  }
  x[u]^=1;flips++;
 };
 vector<int>old(n);
 for(int iter=0;iter<50&&!expired();iter++){
  long long changed=0;
  for(int u=1;u<n&&!expired();u++)if(gain[u]>0){flip(u);changed++;}
  if(changed)continue;
  // all single-flip local gains <=0; a pair can improve if its incident
  // edge satisfaction contribution was double-counted. Actual parallel edge
  // correction sum across all edges of that pair.
  for(int u=1;u<n&&!expired();u++){
   for(auto[v,i]:adj[u])if(v>u){
    int shared=0;for(auto[w,j]:adj[u])if(w==v)shared+=((x[u]^x[v])!=edges[j].s)?1:-1;
    int g=gain[u]+gain[v]-2*shared;
    if(g>0){flip(u);flip(v);changed+=2;break;}
   }
  }
  if(!changed)break;
 }
 cerr<<"flips "<<flips<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
 for(int q:x)cout<<q<<" ";cout<<"\n";
}
