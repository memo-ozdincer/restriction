#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>
#include <unordered_map>
#include <queue>
#include <string>
#include <cassert>
using namespace std;
using U=uint64_t;
struct Cache{
 int n;vector<pair<int,int>>pairs;vector<array<uint8_t,9>>p,inv;vector<vector<int>>neighbors;
 Cache(int N):n(N){
  for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)pairs.push_back({i,j});
  array<uint8_t,9>x{};for(int i=0;i<n;i++)x[i]=i;
  unordered_map<U,int> idx;
  auto key=[&](auto& a){U k=0;for(int i=0;i<n;i++)k|=U(a[i])<<(4*i);return k;};
  do{idx[key(x)]=p.size();p.push_back(x);array<uint8_t,9>v{};for(int i=0;i<n;i++)v[x[i]]=i;inv.push_back(v);}while(next_permutation(x.begin(),x.begin()+n));
  neighbors.resize(p.size());
  for(int i=0;i<(int)p.size();i++){auto a=p[i];for(auto [u,v]:pairs){swap(a[u],a[v]);neighbors[i].push_back(idx.at(key(a)));swap(a[u],a[v]);}}
 }
 void test(U mask,string name){
  int A[9][9]={},D[9][9];vector<int>e;for(int i=0;i<n;i++)for(int j=0;j<n;j++)D[i][j]=i==j?0:n;
  for(int k=0;k<(int)pairs.size();k++)if(mask>>k&1){auto[a,b]=pairs[k];A[a][b]=A[b][a]=D[a][b]=D[b][a]=1;e.push_back(k);}
  for(int k=0;k<n;k++)for(int i=0;i<n;i++)for(int j=0;j<n;j++)D[i][j]=min(D[i][j],D[i][k]+D[k][j]);
  vector<int>dist(p.size(),-1),q; q.reserve(p.size());
  for(int i=0;i<(int)p.size();i++){bool aut=true;for(int k:e){auto[a,b]=pairs[k];if(!A[p[i][a]][p[i][b]]){aut=false;break;}}if(aut){dist[i]=0;q.push_back(i);}}
  size_t aut=q.size();for(size_t ix=0;ix<q.size();ix++){int i=q[ix];for(int k:e){int j=neighbors[i][k];if(dist[j]<0){dist[j]=dist[i]+1;q.push_back(j);}}}
  assert(q.size()==p.size());
  int worst=0,wp=0,wa=0,wb=0;vector<uint8_t>dp(p.size());
  for(int k:e){auto[a,b]=pairs[k];
   for(int i:q){
    int cur=D[inv[i][a]][inv[i][b]];
    if(cur==1){dp[i]=0;continue;}
    int minimum=255;
    for(int z:e){int j=neighbors[i][z];if(dist[j]==dist[i]-1){int penalty=(D[inv[j][a]][inv[j][b]]>=cur);minimum=min(minimum,int(dp[j])+penalty);}}
    assert(minimum<255);dp[i]=minimum;
    if(minimum>worst){worst=minimum;wp=i;wa=a;wb=b;}
   }
  }
  cout<<n<<" "<<mask<<" "<<name<<" "<<worst<<" "<<aut<<" "<<dist[wp]<<" "<<wa<<" "<<wb<<" ";for(int j=0;j<n;j++)cout<<int(p[wp][j]);cout<<"\n";
 }
};
int main(){int n,old=0;U mask;string name;Cache *cache=nullptr;while(cin>>n>>mask>>name){if(n!=old){delete cache;cache=new Cache(n);old=n;}cache->test(mask,name);cout.flush();}delete cache;}
