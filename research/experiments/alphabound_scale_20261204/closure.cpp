#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
int main(){
 const int n=5, P=n*(n-1)/2, N=1<<P, M=120;
 vector<pair<int,int>> pairs; int pid[n][n]{};
 for(int a=0;a<n;a++)for(int b=a+1;b<n;b++){pid[a][b]=pid[b][a]=pairs.size();pairs.push_back({a,b});}
 auto q=[&](int m,int a,int b){return ((m>>pid[a][b])&1)^(a>b);};
 vector<int> pidx; vector<array<int,n>> perms;
 array<int,n> p; iota(p.begin(),p.end(),0);
 do {int m=0;for(auto [a,b]:pairs)m|=(p[a]>p[b])<<pid[a][b];pidx.push_back(m);perms.push_back(p);}while(next_permutation(p.begin(),p.end()));
 vector<vector<int>> legal(P),legal_p(P);
 for(int i=0;i<P;i++){auto [a,b]=pairs[i];for(int m=0;m<N;m++){
   bool ok=true;for(int c=0;c<n;c++)if(c!=a&&c!=b&&q(m,a,c)!=q(m,b,c))ok=false;
   if(ok)legal[i].push_back(m);}
   for(int j=0;j<M;j++)if(abs(perms[j][a]-perms[j][b])==1)legal_p[i].push_back(j);}
 vector<vector<int>> d(M,vector<int>(M));for(int i=0;i<M;i++)for(int j=0;j<M;j++)d[i][j]=__builtin_popcount(pidx[i]^pidx[j]);
 struct Node{string s;int parent;int gate;};vector<Node> Q;Q.reserve(250000);
 unordered_map<string,int> seen;seen.reserve(250000);string z(N+M,0);seen[z]=0;Q.push_back({z,-1,-1});
 auto start=chrono::steady_clock::now();int processed=0;
 vector<int> v(N),w(M);
 for(int qidx=0;qidx<(int)Q.size();qidx++){
   processed=qidx+1; const auto src=Q[qidx].s;
   for(int g=0;g<P;g++){
     fill(v.begin(),v.end(),100);
     for(int mask:legal[g])v[mask]=(int)(int8_t)src[mask];
     for(int b=0;b<P;b++)for(int i=0;i<N;i+=(2<<b))for(int j=i;j<i+(1<<b);j++){
       int u=v[j],k=v[j+(1<<b)];v[j]=min(u,k+1);v[j+(1<<b)]=min(k,u+1);}
     for(int i=0;i<M;i++){int b=100;for(int j:legal_p[g])b=min(b,d[i][j]+(int)(int8_t)src[N+j]);w[i]=b;}
     for(int i=0;i<M;i++)if(v[pidx[i]]!=w[i]){
       cerr<<"GAP "<<qidx<<" "<<g<<" abstract="<<v[pidx[i]]<<" exact="<<w[i]<<" start=";
       for(auto a:perms[i])cerr<<a<<",";cerr<<" sequence="<<pairs[g].first<<":"<<pairs[g].second<<" ";
       int u=qidx;while(Q[u].parent!=-1){int k=Q[u].gate;cerr<<pairs[k].first<<":"<<pairs[k].second<<" ";u=Q[u].parent;}cerr<<"\n";
       return 2;
     }
     string s(N+M,0);int off=v[0];for(int i=0;i<N;i++)s[i]=char(int8_t(v[i]-off));for(int i=0;i<M;i++)s[N+i]=char(int8_t(w[i]-off));
     if(!seen.count(s)){int idx=Q.size();seen[s]=idx;Q.push_back({std::move(s),qidx,g});}
   }
   if(processed%10000==0)cerr<<processed<<" states "<<Q.size()<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
   if(Q.size()>=250000 || chrono::duration<double>(chrono::steady_clock::now()-start).count()>45.)break;
 }
 cout<<"processed "<<processed<<" states "<<Q.size()<<" closure "<<(processed==int(Q.size()))<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
