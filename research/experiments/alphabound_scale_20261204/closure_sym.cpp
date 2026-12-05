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
 // For each physical ordering p[old]=new-label, map new tournament to old tournament.
 vector<vector<int>> maps(M,vector<int>(N));
 for(int i=0;i<M;i++){
   auto p=perms[i];array<int,n> inv; for(int a=0;a<n;a++)inv[p[a]]=a;
   int off=pidx[i],bits[P];for(int k=0;k<P;k++){auto [a,b]=pairs[k];bits[k]=1<<pid[inv[a]][inv[b]];}
   for(int m=0;m<N;m++){
     int old=off;for(int k=0;k<P;k++)if((m>>k)&1)old^=bits[k];maps[i][m]=old;}
   if(maps[i][0]!=pidx[i])return 3;
 }
 struct Node{string s;vector<uint8_t> seq;};vector<Node> Q;Q.reserve(50000);
 unordered_map<string,int> seen;seen.reserve(50000);string z(N,0);seen[z]=0;Q.push_back({z,{}});
 auto start=chrono::steady_clock::now();int processed=0;
 vector<int> v(N),w(M);
 for(int qi=0;qi<(int)Q.size();qi++){
   processed=qi+1; const string src=Q[qi].s;const auto seq=Q[qi].seq;
   for(int g=0;g<P;g++){
     fill(v.begin(),v.end(),100);
     for(int mask:legal[g])v[mask]=(int)(int8_t)src[mask];
     for(int b=0;b<P;b++)for(int i=0;i<N;i+=(2<<b))for(int j=i;j<i+(1<<b);j++){
       int u=v[j],k=v[j+(1<<b)];v[j]=min(u,k+1);v[j+(1<<b)]=min(k,u+1);}
     for(int i=0;i<M;i++){int b=100;for(int j:legal_p[g])b=min(b,d[i][j]+(int)(int8_t)src[pidx[j]]);w[i]=b;}
     for(int i=0;i<M;i++)if(v[pidx[i]]!=w[i]){
       cerr<<"GAP "<<qi<<" "<<g<<" normalized abstract="<<v[pidx[i]]<<" exact="<<w[i]<<" start=";
       for(auto a:perms[i])cerr<<a<<",";cerr<<" sequence="<<pairs[g].first<<":"<<pairs[g].second<<" ";
       for(int k:seq)cerr<<pairs[k].first<<":"<<pairs[k].second<<" ";cerr<<"\n";return 2;}
     int off=*min_element(w.begin(),w.end()),best=-1;
     for(int i=0;i<M;i++)if(w[i]==off){
       if(best<0){best=i;continue;}
       bool smaller=false;
       for(int m=0;m<N;m++){
         int a=v[maps[i][m]],b=v[maps[best][m]];if(a==b)continue;smaller=a<b;break;}
       if(smaller)best=i;
     }
     string s(N,0);for(int m=0;m<N;m++)s[m]=char(int8_t(v[maps[best][m]]-off));
     if(!seen.count(s)){
       auto perm=perms[best];vector<uint8_t> newseq;
       auto relabel=[&](int k){auto [a,b]=pairs[k];return pid[perm[a]][perm[b]];};
       newseq.push_back(relabel(g));for(int k:seq)newseq.push_back(relabel(k));
       int idx=Q.size();seen[s]=idx;Q.push_back({std::move(s),std::move(newseq)});
     }
   }
   if(processed%10000==0)cerr<<processed<<" orbit states "<<Q.size()<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
   if(Q.size()>=2000000 || chrono::duration<double>(chrono::steady_clock::now()-start).count()>180.)break;
 }
 cout<<"processed "<<processed<<" orbit_states "<<Q.size()<<" closure "<<(processed==int(Q.size()))<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
