#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;using U=uint64_t;using H=array<int,65>;
int n;
int pop(U x){return __builtin_popcountll(x);}
vector<U> trans(const vector<U>&a){vector<U>b(n);for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(a[i]>>j&1)b[j]|=1ull<<i;return b;}
vector<U> inverse(vector<U>a){vector<U>b(n);for(int i=0;i<n;i++)b[i]=1ull<<i;for(int c=0;c<n;c++){int j=c;while(!(a[j]>>c&1))j++;swap(a[c],a[j]);swap(b[c],b[j]);for(int i=0;i<n;i++)if(i!=c&&(a[i]>>c&1)){a[i]^=a[c];b[i]^=b[c];}}return b;}
void delta(H&h,int old,int nw){h[old]--;h[nw]++;}
bool better(const H&a,const H&b){for(int i=1;i<=n;i++)if(a[i]!=b[i])return a[i]>b[i];return false;}
struct Result{vector<pair<int,int>>seq;bool ok;long long examined;double seconds;};
Result solve(vector<U> ar){
 auto start=chrono::steady_clock::now();auto ac=trans(ar);auto br=inverse(ar);auto bc=trans(br);vector<int> rw(n),cw(n),iw(n),icw(n);vector<pair<int,int>>seq;long long examined=0;int stale=0;H bestever{};bool init=true;vector<U>prev;bool ok=false;
 for(int t=0;t<10000;t++){
  H h{};bool perm=true;for(int i=0;i<n;i++){rw[i]=pop(ar[i]);cw[i]=pop(ac[i]);iw[i]=pop(br[i]);icw[i]=pop(bc[i]);h[rw[i]]++;h[cw[i]]++;h[iw[i]]++;h[icw[i]]++;perm&=(rw[i]==1);}
  if(perm){ok=true;break;}
  if(init||better(h,bestever)){bestever=h;stale=0;init=false;}else stale++;
  if(stale>2*n+100)break;
  int a=-1,b=-1;H best{};
  for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(i!=j&&(ar[i]&ar[j])){
   H nh=h;delta(nh,rw[j],pop(ar[i]^ar[j]));delta(nh,icw[i],pop(bc[i]^bc[j]));
   U set=ar[i];while(set){int c=__builtin_ctzll(set);set&=set-1;delta(nh,cw[c],cw[c]+((ac[c]>>j&1)?-1:1));}
   set=bc[j];while(set){int r=__builtin_ctzll(set);set&=set-1;delta(nh,iw[r],iw[r]+((br[r]>>i&1)?-1:1));}
   examined++;if(a<0||better(nh,best)){a=i;b=j;best=nh;}
  }
  if(a<0)break;
  prev=ar;ar[b]^=ar[a];U set=ar[a];while(set){int c=__builtin_ctzll(set);set&=set-1;ac[c]^=1ull<<b;}
  bc[a]^=bc[b];set=bc[b];while(set){int r=__builtin_ctzll(set);set&=set-1;br[r]^=1ull<<a;}
  if(seq.size()>=1&&seq.back()==make_pair(a,b))break;seq.emplace_back(a,b);
 }
 if(ok){for(int i=0;i<n;i++){if(ar[i]==(1ull<<i))continue;int j=i+1;while(j<n&&ar[j]!=(1ull<<i))j++;assert(j<n);seq.emplace_back(i,j);seq.emplace_back(j,i);seq.emplace_back(i,j);swap(ar[i],ar[j]);}for(int i=0;i<n;i++)assert(ar[i]==(1ull<<i));}
 double sec=chrono::duration<double>(chrono::steady_clock::now()-start).count();return {seq,ok,examined,sec};
}
int main(){int B;if(!(cin>>n>>B)||n<2||n>64)return 2;for(int i=0;i<B;i++){vector<U>a(n);for(U&x:a)cin>>x;auto q=solve(a);cout<<q.ok<<" "<<q.seq.size()<<" "<<q.examined<<" "<<q.seconds;for(auto [a,b]:q.seq)cout<<" "<<a<<" "<<b;cout<<"\n";}return 0;}
