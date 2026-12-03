#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <queue>
#include <tuple>
#include <unordered_map>
#include <vector>
using namespace std;
using Key=unsigned long long;
struct Pattern {array<int,4> wires; int weight; vector<array<int,24>> cost;};
struct Node {int f,g,i; Key layout;};
struct Order {bool operator()(const Node&a,const Node&b)const{return tie(a.f,b.g,b.i,a.layout)>tie(b.f,a.g,a.i,b.layout);}};
struct Record {int g; Key parent; int action;};
int main(int argc,char**argv){
 int mode=stoi(argv[1]),cap=stoi(argv[2]);
 int n,m,k,upper,den;cin>>n>>m>>k>>upper>>den;
 vector<pair<int,int>> gates(m);for(auto &[a,b]:gates)cin>>a>>b;
 vector<Pattern> pat(k);
 for(auto &p:pat){for(int &a:p.wires)cin>>a;cin>>p.weight;p.cost.resize(m+1);for(auto &row:p.cost)for(int &v:row)cin>>v;}
 vector<array<int,4>> nextpairs(m);
 for(int i=0;i<m;i++){
   auto [a,b]=gates[i];int j=i+1;
   while(j<m && (gates[j]==gates[i] || gates[j]==make_pair(b,a)))j++;
   auto follow=j<m?gates[j]:gates[i];nextpairs[i]={a,b,follow.first,follow.second};
 }
 auto start=chrono::steady_clock::now();
 auto pos=[&](Key l){array<int,12> z{};for(int a=0;a<n;a++)z[(l>>(4*a))&15]=a;return z;};
 auto advance=[&](const auto &z,int i){while(i<m && abs(z[gates[i].first]-z[gates[i].second])==1)i++;return i;};
 auto h=[&](const auto &z,int i){
   int v=0;for(int j=i;j<m;j++)v=max(v,abs(z[gates[j].first]-z[gates[j].second])-1);
   if(mode>=2 && i<m){
     // Remove all other tokens. Exact two-demand routing on the remaining
     // at most four tokens uses a shortest approach to the first pair.
     auto u=nextpairs[i];auto vpos=u;
     for(int a=0;a<4;a++){
       int rank=0;for(int b=0;b<4;b++)if(z[u[b]]<z[u[a]] && find(u.begin(),u.begin()+b,u[b])==u.begin()+b)rank++;
       vpos[a]=rank;
     }
     int left=min(vpos[0],vpos[1]),right=max(vpos[0],vpos[1]),two=100;
     for(int meet=left;meet<right;meet++){
       auto after=[&](int x){if(x==left)return meet;if(x==right)return meet+1;
         if(x>left && x<=meet)return x-1;if(x>meet && x<right)return x+1;return x;};
       two=min(two,right-left-1+max(0,abs(after(vpos[2])-after(vpos[3]))-1));
     }
     v=max(v,two);
   }
   if(mode%2){long long total=0;for(const auto &p:pat){int idx=0;
     // Rank the permutation of positions, not of tokens: Python tables use this convention.
     for(int a=0;a<3;a++){int digit=0;for(int b=a+1;b<4;b++)digit+=z[p.wires[b]]<z[p.wires[a]];idx=idx*(4-a)+digit;}
     total+=1LL*p.weight*p.cost[i][idx];}
     v=max(v,int((total+den-1)/den));}
   return v;
 };
 Key init=0;for(int a=0;a<n;a++)init|=Key(a)<<(4*a);
 auto key=[](Key l,int i){return l<<12|i;};int first=advance(pos(init),0);
 priority_queue<Node,vector<Node>,Order> q;
 unordered_map<Key,Record> data;data[key(init,first)]={0,0,-1};q.push({h(pos(init),first),0,first,init});
 int expanded=0,lower=upper,best=upper;bool exact=false;vector<int> actions;
 while(!q.empty()){
   auto cur=q.top();q.pop();Key id=key(cur.layout,cur.i);
   if(data[id].g!=cur.g)continue;
   lower=min(upper,cur.f);
   if(cur.f>=upper){exact=true;break;}
   if(cur.i==m){best=cur.g;exact=true;
     while(data[id].action>=0){actions.push_back(data[id].action);id=data[id].parent;}
     reverse(actions.begin(),actions.end());break;}
   if(expanded==cap)break;
   expanded++;
   for(int a=0;a<n-1;a++){
     Key mask=((cur.layout>>(4*a))^(cur.layout>>(4*(a+1))))&15;
     Key l=cur.layout^(mask<<(4*a))^(mask<<(4*(a+1)));
     auto z=pos(l);int i=advance(z,cur.i),g=cur.g+1;Key id2=key(l,i);
     auto it=data.find(id2);if(it!=data.end() && it->second.g<=g)continue;
     int estimate=g+h(z,i);if(estimate>=upper)continue;
     data[id2]={g,id,a};q.push({estimate,g,i,l});
   }
 }
 if(q.empty() && expanded<cap && !exact){lower=upper;exact=true;}
 cout<<lower<<" "<<best<<" "<<exact<<" "<<expanded<<" "<<data.size()<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
 for(int a:actions)cout<<a<<" ";cout<<"\n";
}
