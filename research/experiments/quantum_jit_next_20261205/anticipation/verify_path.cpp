#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <queue>
#include <unordered_map>
#include <vector>
using namespace std;
using P=array<uint8_t,10>;
uint64_t key(P const&p,int n){uint64_t k=0;for(int i=0;i<n;i++)k|=uint64_t(p[i])<<(4*i);return k;}
void check(int n){
 auto start=chrono::steady_clock::now();
 vector<P>p,invp;unordered_map<uint64_t,int>idx;
 P a{};for(int i=0;i<n;i++)a[i]=i;
 do{idx[key(a,n)]=p.size();p.push_back(a);P v{};for(int i=0;i<n;i++)v[a[i]]=i;invp.push_back(v);}while(next_permutation(a.begin(),a.begin()+n));
 vector<array<int,9>>nbr(p.size());
 for(int i=0;i<(int)p.size();i++){
  P b=p[i];for(int j=0;j<n-1;j++){swap(b[j],b[j+1]);nbr[i][j]=idx.at(key(b,n));swap(b[j],b[j+1]);}
 }
 vector<int>dist(p.size(),-1),q={0,int(p.size())-1};dist[0]=dist.back()=0;
 for(size_t i=0;i<q.size();i++)for(int k=0;k<n-1;k++){
  int z=nbr[q[i]][k];if(dist[z]<0){dist[z]=dist[q[i]]+1;q.push_back(z);}
 }
 assert(q.size()==p.size());vector<uint16_t>dp(p.size());
 int worst=0,wp=0,wgate=0;uint64_t checks=0,bad=0;
 for(int a=0;a<n-1;a++){
  for(int i:q){
   int lo=min(invp[i][a],invp[i][a+1]),hi=max(invp[i][a],invp[i][a+1]),cur=hi-lo;
   if(cur==1)dp[i]=0;else{
    int v=10000;
    for(int k=0;k<n-1;k++){
     int j=nbr[i][k];if(dist[j]!=dist[i]-1)continue;
     int nxt=abs(int(invp[j][a])-int(invp[j][a+1]));
     v=min(v,int(dp[j])+(nxt>=cur));
    }
    assert(v<10000);dp[i]=v;
   }
   int I=0;for(int j=0;j<n;j++)for(int k=j+1;k<n;k++)I+=(p[i][j]>p[i][k]);
   int K=0,H=0,L=0;for(int j=lo+1;j<hi;j++){
    if(p[i][j]>a+1)H++;
    else{assert(p[i][j]<a);L++;K+=H;}
   }
   int T=n*(n-1)/2,pred=2*I<T?K:2*I>T?L*H-K:min(K,L*H-K);
   if(pred!=dp[i])bad++;
   checks++;if(dp[i]>worst){worst=dp[i];wp=i;wgate=a;}
  }
 }
 int expected=max(0,(n*(n-1)+3)/4-n+1);
 cout<<"{\"n\":"<<n<<",\"layouts\":"<<p.size()<<",\"layout_gate_checks\":"<<checks<<",\"mismatches\":"<<bad<<",\"actual_budget\":"<<worst<<",\"predicted_budget\":"<<expected<<",\"worst_layout\":[";
 for(int j=0;j<n;j++)cout<<(j?",":"")<<int(p[wp][j]);
 cout<<"],\"worst_gate\":["<<wgate<<","<<wgate+1<<"],\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"}\n";
 assert(!bad&&worst==expected);
}
int main(){for(int n=2;n<=9;n++)check(n);}
