#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <deque>
#include <iostream>
#include <numeric>
#include <unordered_set>
#include <vector>
using namespace std;
using P=vector<int>;
using State=vector<pair<int,int>>;
struct Hash{size_t operator()(const State&v)const{size_t h=1469598103934665603ULL;for(auto [a,b]:v){h^=(uint64_t(a)<<8)|uint8_t(b);h*=1099511628211ULL;}return h;}};
struct G{int cost;vector<int> ends;};
struct Node{State p;bool live;int parent,act;};
int main(int argc,char**argv){
 int n=atoi(argv[1]),anch=atoi(argv[2]),C=2,D=atoi(argv[3]),S=atoi(argv[4]),cap=atoi(argv[5]);
 vector<int>fact(n+1,1);for(int i=1;i<=n;i++)fact[i]=fact[i-1]*i;
 auto rankp=[&](P const&p){int r=0;for(int i=0;i<n;i++){int c=0;for(int j=i+1;j<n;j++)c+=p[j]<p[i];r+=c*fact[n-i-1];}return r;};
 int N=fact[n];P p(n);iota(p.begin(),p.end(),0);
 vector<vector<G>> gs(N);vector<P> refs(N);
 do{int j=rankp(p);for(int a=0;a<n-1;a++){
  int l=find(p.begin(),p.end(),a)-p.begin(),r=find(p.begin(),p.end(),a+1)-p.begin();auto q=p;swap(q[l],q[r]);refs[j].push_back(rankp(q));
  if(l>r)swap(l,r);int g=r-l-1;G z{g,{}};
  for(int k=0;k<=g;k++){q.clear();for(int b=0;b<l;b++)q.push_back(p[b]);for(int b=l+1;b<=l+k;b++)q.push_back(p[b]);q.push_back(p[l]);q.push_back(p[r]);for(int b=l+k+1;b<r;b++)q.push_back(p[b]);for(int b=r+1;b<n;b++)q.push_back(p[b]);z.ends.push_back(rankp(q));}
  gs[j].push_back(move(z));
 }
 if(anch){int l=find(p.begin(),p.end(),0)-p.begin(),r=find(p.begin(),p.end(),n-1)-p.begin();auto q=p;q.erase(q.begin()+l);q.insert(q.begin(),0);gs[j].push_back({l,{rankp(q)}});q=p;q.erase(q.begin()+r);q.push_back(n-1);gs[j].push_back({n-1-r,{rankp(q)}});}
 }while(next_permutation(p.begin(),p.end()));
 vector<Node> nodes;nodes.reserve(cap+1);
 vector<unordered_set<int>> inv(N);unordered_set<State,Hash> seen;
 vector<int>tmp(N,D+1),cand(N,D+1),touched;
 vector<int>stamp(cap+1,-1);int tclock=0,live=0;
 auto dominates=[](State const&a,State const&b){ // a worse than b
  if(a.size()>b.size())return false;
  size_t j=0;for(auto [p,c]:a){while(j<b.size()&&b[j].first<p)j++;if(j==b.size()||b[j].first!=p||c<b[j].second)return false;}
  return true;
 };
 auto add=[&](State z,int par,int act){
  if(seen.count(z))return false;
  ++tclock;
  for(auto [i,c]:z)for(int a:inv[i]){if(stamp[a]==tclock)continue;stamp[a]=tclock;if(dominates(nodes[a].p,z))return false;}
  int pivot=z[0].first;for(auto [i,c]:z)if(inv[i].size()<inv[pivot].size())pivot=i;
  vector<int>remove;
  for(int a:inv[pivot])if(dominates(z,nodes[a].p))remove.push_back(a);
  for(int a:remove){nodes[a].live=false;live--;for(auto [i,c]:nodes[a].p)inv[i].erase(a);}
  int id=nodes.size();assert(id<=cap);seen.insert(z);nodes.push_back({move(z),true,par,act});live++;
  for(auto [i,c]:nodes.back().p)inv[i].insert(id);return true;
 };
 add({{0,0}},-1,-1);
 auto witness=[&](int id,int act){P trace={act};while(nodes[id].parent>=0){trace.push_back(nodes[id].act);id=nodes[id].parent;}reverse(trace.begin(),trace.end());for(int a:trace)cout<<a<<" ";cout<<"\n";};
 int checked=0;
 for(int q=0;q<(int)nodes.size();q++){
  if(!nodes[q].live)continue;checked++;
  State x=nodes[q].p;
  for(int a=0;a<n-1+2*anch;a++){
   int mn=D+1;touched.clear();
   for(auto[i,c]:x){auto &g=gs[i][a];int z=c+g.cost;if(z>D)continue;mn=min(mn,z);for(int v:g.ends){if(tmp[v]==D+1)touched.push_back(v);tmp[v]=min(tmp[v],z);}}
   if(mn>0){cout<<"FAIL "<<n<<" "<<anch<<" "<<D<<" "<<S<<" "<<nodes.size()<<" "<<live<<" "<<checked<<"\n";witness(q,a);return 0;}
   sort(touched.begin(),touched.end());State z;for(int v:touched){z.emplace_back(v,tmp[v]);tmp[v]=D+1;}add(move(z),q,a);
   if((int)nodes.size()>=cap){cout<<"CAP "<<n<<" "<<anch<<" "<<D<<" "<<S<<" "<<nodes.size()<<" "<<live<<" "<<checked<<"\n";return 0;}
  }
  for(int a=0;a<n-1;a++){State z;for(auto[i,c]:x)z.emplace_back(refs[i][a],max(-S,c-C));sort(z.begin(),z.end());add(move(z),q,128+a);
    if((int)nodes.size()>=cap){cout<<"CAP "<<n<<" "<<anch<<" "<<D<<" "<<S<<" "<<nodes.size()<<" "<<live<<" "<<checked<<"\n";return 0;}
  }
  if(q%10000==0)cerr<<"progress "<<q<<" "<<nodes.size()<<" "<<live<<"\n";
 }
 cout<<"CLOSED "<<n<<" "<<anch<<" "<<D<<" "<<S<<" "<<nodes.size()<<" "<<live<<" "<<checked<<"\n";
 for(auto&v:nodes)if(v.live){cout<<v.p.size();for(auto[i,c]:v.p)cout<<" "<<i<<" "<<c;cout<<"\n";}
}
