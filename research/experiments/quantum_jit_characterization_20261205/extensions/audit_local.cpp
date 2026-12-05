#include <algorithm>
#include <array>
#include <vector>
#include <set>
#include <string>
#include <iostream>
using namespace std;
using E=pair<int,int>;
bool edge(int m,int i,int j,int n){if(i>j)swap(i,j);if(i==j)return false;return m>>((i*(2*n-i-1))/2+j-i-1)&1;}
bool aut(int m,const vector<int>&p,int n){
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)if(edge(m,i,j,n)!=edge(m,p[i],p[j],n))return false;
 return true;
}
bool cycle(int m,int n,int k){
 vector<int>p(n);for(int i=0;i<n;i++)p[i]=i;
 do{bool ok=true;for(int i=0;i<k;i++)if(!edge(m,p[i],p[(i+1)%k],n)){ok=false;break;}if(ok)return true;}while(next_permutation(p.begin(),p.end()));
 return false;
}
int main(){
 vector<vector<E>>required={{{0,1},{0,2},{0,3},{1,2}},{{0,2},{2,3},{1,3}},{{0,1},{1,2},{1,3}}};
 vector<vector<int>>initial={{2,1,3,0},{2,3,0,1},{1,2,0,3}};
 vector<E>gates={{1,3},{0,1},{0,3}};
 set<array<int,6>>sig;
 for(int c=0;c<3;c++)for(int n=4;n<=7;n++){
  vector<E>extra;
  vector<E>pairs;
  int baseline=0,id=0;
  for(int i=0;i<n;i++)for(int j=i+1;j<n;j++,id++){
   E e={i,j};pairs.push_back(e);
   if(i<4&&j<4){if(find(required[c].begin(),required[c].end(),e)!=required[c].end())baseline|=1<<id;}
   else extra.push_back(e);
  }
  vector<int>p=initial[c];for(int i=4;i<n;i++)p.push_back(i);
  auto [a,b]=gates[c];
  for(int mask=0;mask<(1<<(int)extra.size());mask++){
   int m=baseline;
   for(int i=0;i<(int)extra.size();i++)if(mask>>i&1){auto [x,y]=extra[i];m|=1<<((x*(2*n-x-1))/2+y-x-1);}
   if(c>0&&cycle(m,n,3))continue;
   if(c==2&&cycle(m,n,5))continue;
   for(E s:pairs){
    auto [x,y]=s;if(!edge(m,x,y,n))continue;
    if(x!=a&&y!=a&&x!=b&&y!=b)continue;
    auto moved=p;swap(moved[x],moved[y]);
    int aa=find(moved.begin(),moved.end(),p[a])-moved.begin();
    int bb=find(moved.begin(),moved.end(),p[b])-moved.begin();
    if(!edge(m,aa,bb,n))continue;
    int support=15|(1<<x)|(1<<y);
    if(support==(1<<n)-1&&aut(m,moved,n))sig.insert({c,n,x,y,-1,-1});
    for(E t:pairs){auto [u,v]=t;if(!edge(m,u,v,n)||(support|(1<<u)|(1<<v))!=(1<<n)-1)continue;
      auto q=moved;swap(q[u],q[v]);if(aut(m,q,n))sig.insert({c,n,x,y,u,v});}
   }
  }
 }
 for(auto x:sig){for(int j:x)cout<<j<<" ";cout<<"\n";}
}
