// Exact radius-two test independent of factorial BFS.
#include <array>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <unordered_set>
#include <vector>
#include <string>
using namespace std;using U=uint64_t;
void run(int n,U target,string name){
 vector<pair<int,int>> pairs,edges;U bit[10][10]={};int D[10][10];
 for(int i=0;i<n;i++)for(int j=0;j<n;j++)D[i][j]=i==j?0:n;
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){U b=1ull<<pairs.size();bit[i][j]=bit[j][i]=b;pairs.push_back({i,j});if(target&b){edges.push_back({i,j});D[i][j]=D[j][i]=1;}}
 for(int k=0;k<n;k++)for(int i=0;i<n;i++)for(int j=0;j<n;j++)D[i][j]=min(D[i][j],D[i][k]+D[k][j]);
 int diam=0;for(int i=0;i<n;i++)for(int j=0;j<n;j++)diam=max(diam,D[i][j]);
 array<int,10> p{};for(int i=0;i<n;i++)p[i]=i;
 auto sig=[&](){U m=0;for(auto[a,b]:edges)m|=bit[p[a]][p[b]];return m;};
 unordered_set<U> one,seen;one.insert(target);
 for(auto[a,b]:edges){swap(p[a],p[b]);one.insert(sig());swap(p[a],p[b]);}
 for(auto[a,b]:edges){
  swap(p[a],p[b]);
  for(auto[c,d]:edges){
   swap(p[c],p[d]);U m=sig();
   if(!one.count(m)&&seen.insert(m).second){
    U missing=target&~m,covered=0;int inv[10];for(int i=0;i<n;i++)inv[p[i]]=i;
    for(auto[u,v]:edges){
     swap(p[u],p[v]);U s=sig();
     if(one.count(s)){
      if(diam<=2)covered|=s;
      else for(int k=0;k<(int)pairs.size();k++)if((missing>>k&1)&&!(covered>>k&1)){
       auto[i,j]=pairs[k];int x=inv[i],y=inv[j];int nx=x==u?v:x==v?u:x,ny=y==u?v:y==v?u:y;
       if(D[nx][ny]<D[x][y])covered|=1ull<<k;
      }
     }
     swap(p[u],p[v]);if((missing&~covered)==0)break;
    }
    if(missing&~covered){int k=__builtin_ctzll(missing&~covered);auto[i,j]=pairs[k];
     cout<<n<<" "<<target<<" "<<name<<" fail2 "<<diam<<" "<<i<<" "<<j<<" ";for(int t=0;t<n;t++)cout<<p[t];cout<<"\n";return;}
   }
   swap(p[c],p[d]);
  }
  swap(p[a],p[b]);
 }
 cout<<n<<" "<<target<<" "<<name<<" "<<(diam<=2?"proved":"no2")<<" "<<diam<<" "<<seen.size()<<"\n";
}
int main(){int n;U mask;string name;while(cin>>n>>mask>>name){run(n,mask,name);cout.flush();}}
