#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <functional>
#include <iostream>
#include <numeric>
#include <random>
#include <unordered_set>
#include <vector>
#include <cstdlib>
using namespace std;
using P=array<uint8_t,25>;
struct Hash {size_t operator()(P const&p)const{size_t z=1469598103934665603ULL;for(auto x:p)z=(z^x)*1099511628211ULL;return z;}};
struct G{
 int n,t;vector<pair<int,int>> edges,non;
 explicit G(int t_):n(5*t_),t(t_){for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)(h(i,j)?non:edges).push_back({i,j});}
 bool h(int i,int j)const{return i/5==j/5&&(abs(i-j)==1||abs(i-j)==4);}
 bool e(int i,int j)const{return i!=j&&!h(i,j);}
 P id()const{P p{};for(int i=0;i<n;i++)p[i]=i;return p;}
 pair<int,int> first_bad(P const&p)const{for(auto [a,b]:non)if(!h(p[a],p[b]))return {a,b};return {-1,-1};}
 bool is_auto(P const&p)const{return first_bad(p).first<0;}
 bool one(P&p)const{
  auto[a,b]=first_bad(p);if(a<0)return true;
  // A correcting transposition must touch at least one endpoint of the
  // first invalid complement edge. No other swap can repair that edge.
  for(int z:{a,b})for(int k=0;k<n;k++)if(e(z,k)){
   swap(p[z],p[k]);bool ok=is_auto(p);swap(p[z],p[k]);if(ok)return true;
  }
  return false;
 }
 bool actual_adj_after(int i,int j,int a,int b)const{
  auto pos=[&](int k){return k==a?b:k==b?a:k;};return e(pos(i),pos(j));
 }
 void radius2()const{
  auto tm=chrono::steady_clock::now();
  unordered_set<P,Hash> states;P p=id();
  for(auto [a,b]:edges){swap(p[a],p[b]);states.insert(p);for(auto[c,d]:edges){swap(p[c],p[d]);states.insert(p);swap(p[c],p[d]);}swap(p[a],p[b]);}
  states.insert(p);
  uint64_t near=0,far=0,pairs=0,first_total=0;
  for(auto cp:states){
   if(one(cp)){near++;continue;}
   far++;vector<pair<int,int>> shortest;
   for(auto[a,b]:edges){swap(cp[a],cp[b]);bool yes=one(cp);swap(cp[a],cp[b]);if(yes)shortest.emplace_back(a,b);}
   assert(!shortest.empty());first_total+=shortest.size();
   for(auto[i,j]:non)if(e(cp[i],cp[j])){
    pairs++;bool ok=false;for(auto[a,b]:shortest)if(actual_adj_after(i,j,a,b)){ok=true;break;}
    if(!ok){cerr<<"counterexample radius2 T="<<t<<" pair="<<i<<","<<j<<" layout=";for(int k=0;k<n;k++)cerr<<int(cp[k])<<",";cerr<<"\n";exit(1);}
   }
  }
  cout<<"{\"phase\":\"radius2\",\"blocks\":"<<t<<",\"n\":"<<n<<",\"layouts\":"<<states.size()<<",\"distance_0_or_1\":"<<near<<",\"distance_2\":"<<far<<",\"violated_pairs\":"<<pairs<<",\"shortest_first_steps_total\":"<<first_total<<",\"failures\":0,\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-tm).count()<<"}\n";
 }
 vector<P> autos()const{
  vector<P>A;auto b=vector<int>(t);iota(b.begin(),b.end(),0);P p{};
  do{
   function<void(int)> rec=[&](int k){
    if(k==t){A.push_back(p);return;}
    for(int s:{-1,1})for(int r=0;r<5;r++){
     for(int j=0;j<5;j++)p[k*5+j]=b[k]*5+(r+s*j+5)%5;
     rec(k+1);
    }
   };rec(0);
  }while(next_permutation(b.begin(),b.end()));
  return A;
 }
 pair<int,array<uint32_t,25>> exact_D(P const&p,vector<P>const&A)const{
  int best=0;array<uint32_t,25>splits{};
  for(auto const&a:A){
   // destination permutation maps current position i to target vertex a[p[i]]
   uint32_t seen=0;array<uint32_t,25>cycles{};int nc=0;
   for(int i=0;i<n;i++)if(!(seen>>i&1)){
    uint32_t mask=0;int j=i;
    do{mask|=1u<<j;j=a[p[j]];}while(j!=i);
    seen|=mask;cycles[nc++]=mask;
   }
   if(nc<best)continue;
   if(nc>best){best=nc;splits.fill(0);}
   for(int c=0;c<nc;c++)if(__builtin_popcount(cycles[c])>1)
    for(int i=0;i<n;i++)if(cycles[c]>>i&1)splits[i]|=cycles[c]^(1u<<i);
  }
  return {n-best,splits};
 }
 void strong(int trials,int direct)const{
  auto tm=chrono::steady_clock::now();auto A=autos();mt19937 rng(121345+t);
  uint64_t pair_count=0,global_count=0,swap_recompute=0,steps_to_orbit=0;
  for(auto const&a:A)assert(is_auto(a));
  for(int z=0;z<trials;z++){
   P start=id();shuffle(start.begin(),start.begin()+n,rng);
   P p=start;auto initial=exact_D(p,A);int initD=initial.first,currentD=initD;auto split=initial.second;
   if(z<direct){for(auto[a,b]:edges){P q=p;swap(q[a],q[b]);int d=exact_D(q,A).first;assert((d==initD-1)==bool(split[a]>>b&1));swap_recompute++;}}
   // Every random far layout and each intermediate in an exact descent.
   while(currentD){
    global_count++;
    vector<pair<int,int>> decreasing;
    for(auto[a,b]:edges)if(split[a]>>b&1)decreasing.emplace_back(a,b);
    assert(!decreasing.empty());
    for(auto[i,j]:non)if(e(p[i],p[j])){
     pair_count++;bool ok=false;for(auto[a,b]:decreasing)if(actual_adj_after(i,j,a,b)){ok=true;break;}
     assert(ok);
    }
    auto[a,b]=decreasing.front();swap(p[a],p[b]);steps_to_orbit++;
    auto nxt=exact_D(p,A);assert(nxt.first==currentD-1);currentD=nxt.first;split=nxt.second;
   }
   assert(is_auto(p));
  }
  cout<<"{\"phase\":\"strong\",\"blocks\":"<<t<<",\"n\":"<<n<<",\"orbit_size\":"<<A.size()<<",\"random_layouts\":"<<trials<<",\"decreasing_steps_verified\":"<<steps_to_orbit<<",\"nonzero_distance_layout_checks\":"<<global_count<<",\"violated_pairs\":"<<pair_count<<",\"direct_swap_recomputes\":"<<swap_recompute<<",\"failures\":0,\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-tm).count()<<"}\n";
 }
};
int main(int argc,char**argv){int t=atoi(argv[1]);G g(t);string phase=argv[2];if(phase=="radius")g.radius2();else g.strong(atoi(argv[3]),argc>4?atoi(argv[4]):0);}
