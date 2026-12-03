#include<algorithm>
#include<array>
#include<cstdint>
#include<iostream>
#include<unordered_map>
#include<vector>
#include<queue>
#include<cmath>
#include<chrono>
#include<cassert>
using U=uint64_t;
const U I=0x8040201008040201ULL;
using namespace std;
array<pair<int,int>,56> A;
U mv(U s,int a){auto [i,j]=A[a];return s^(((s>>(8*i))&255)<<(8*j));}
int pop(U s){return __builtin_popcountll(s);}
U tr(U s){U t=0;for(int i=0;i<8;i++)for(int j=0;j<8;j++)if((s>>(8*i+j))&1)t|=1ULL<<(8*j+i);return t;}
U iv(U s){unsigned a[8],b[8];for(int i=0;i<8;i++){a[i]=(s>>(8*i))&255;b[i]=1<<i;}for(int i=0;i<8;i++){int j=i;while(j<8&&!(a[j]&(1<<i)))j++;assert(j<8);swap(a[i],a[j]);swap(b[i],b[j]);for(int k=0;k<8;k++)if(k!=i&&(a[k]&(1<<i))){a[k]^=a[i];b[k]^=b[i];}}U t=0;for(int i=0;i<8;i++)t|=U(b[i])<<(8*i);return t;}
int lb(U s){U x=s^I;int r=0;for(int i=0;i<8;i++)r+=((x>>(8*i))&255)!=0;U c=x|(x>>8)|(x>>16)|(x>>24)|(x>>32)|(x>>40)|(x>>48)|(x>>56);return max(r,pop(c&255));}
double prod(U s){static double logs[9]={0,0,log(2.),log(3.),log(4.),log(5.),log(6.),log(7.),log(8.)};double h=0;for(int i=0;i<8;i++)h+=logs[pop((s>>(8*i))&255)];return h;}
double heur(U s,double r){U v=iv(s);double q=(prod(s)+prod(tr(s))+prod(v)+prod(tr(v)))/32;return max(double(lb(s)),r*q);}
bool isperm(U s){for(int i=0;i<8;i++)if(pop((s>>(8*i))&255)!=1)return false;return true;}
int aid(int i,int j){return 7*i+j-(j>i);}
vector<int> swapend(U s){vector<int> a;for(int i=0;i<8;i++)if(((s>>(8*i))&255)!=(1ULL<<i)){int j=i+1;while(j<8&&((s>>(8*j))&255)!=(1ULL<<i))j++;assert(j<8);for(auto z:{aid(i,j),aid(j,i),aid(i,j)}){s=mv(s,z);a.push_back(z);}}assert(s==I);return a;}
struct Node{U s;int parent,gate,g;};
struct Item{double f;int g,i;bool operator<(const Item&o)const{return f!=o.f?f>o.f:g!=o.g?g<o.g:i>o.i;}};
void run(U root,int incumbent,int budget,double r){
 auto t=chrono::steady_clock::now();vector<Node> nodes;nodes.push_back({root,-1,-1,0});
 unordered_map<U,int> seen;seen.reserve(budget);seen[root]=0;priority_queue<Item> q;q.push({heur(root,r),0,0});int gen=0,expanded=0,pruned=0;vector<int> best;int bound=incumbent;bool success=false;
 while(!q.empty()&&gen<budget){
  auto item=q.top();q.pop();Node x=nodes[item.i];if(seen[x.s]!=x.g)continue;if(x.g+lb(x.s)>=bound){pruned++;continue;}
  if(isperm(x.s)){auto z=swapend(x.s);if(x.g+int(z.size())<bound){vector<int> p;int j=item.i;while(nodes[j].parent>=0){p.push_back(nodes[j].gate);j=nodes[j].parent;}reverse(p.begin(),p.end());p.insert(p.end(),z.begin(),z.end());bound=p.size();best=p;success=true;}}
  if(x.g+1>=bound)continue;
  expanded++;
  for(int a=0;a<56&&gen<budget;a++){gen++;
   U y=mv(x.s,a);int g=x.g+1,nl=lb(y);if(g+nl>=bound){pruned++;continue;}auto it=seen.find(y);if(it!=seen.end()&&it->second<=g)continue;
   seen[y]=g;int j=nodes.size();nodes.push_back({y,item.i,a,g});q.push({g+heur(y,r),g,j});
  }
 }
 if(success){U x=root;for(int a:best)x=mv(x,a);assert(x==I);}
 double sec=chrono::duration<double>(chrono::steady_clock::now()-t).count();cout<<"{\"r\":"<<r<<",\"generated\":"<<gen<<",\"expanded\":"<<expanded<<",\"inserted\":"<<nodes.size()<<",\"pruned\":"<<pruned<<",\"seconds\":"<<sec<<",\"queue_exhausted\":"<<(q.empty()?"true":"false")<<",\"candidate\":";if(!success)cout<<"null";else{cout<<"[";for(int i=0;i<(int)best.size();i++)cout<<(i?",":"")<<best[i];cout<<"]";}cout<<"}";
}
int main(int argc,char**argv){if(argc!=4)return 2;int i=0;for(int a=0;a<8;a++)for(int b=0;b<8;b++)if(a!=b)A[i++]={a,b};U s=stoull(argv[1]);int bound=stoi(argv[2]),budget=stoi(argv[3]);cout<<"[";for(double r:{3.,6.5,10.,20.}){if(r!=3.)cout<<",";run(s,bound,budget,r);}cout<<"]\n";}
