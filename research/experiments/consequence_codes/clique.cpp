#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <set>
#include <vector>
using Word=uint32_t;using State=std::array<uint64_t,8>;
class Clique {
 public:
  int chunks;std::vector<State> adjacency;
  uint64_t nodes=0;
  explicit Clique(const std::vector<Word>& words):chunks((words.size()+63)/64),adjacency(words.size()) {
   for(int i=0;i<(int)words.size();i++)for(int j=0;j<i;j++)if(__builtin_popcount(words[i]&words[j])<=2){
    adjacency[i][j/64]|=1ull<<(j%64);adjacency[j][i/64]|=1ull<<(i%64);
   }
  }
  bool find(State pool,int need){
   if(!need)return true;
   nodes++;
   int order[512],upper[512],n=0,bound=0;
   State remaining=pool;
   while(true){
    bool used=false;State chain=remaining;
    for(int u=0;u<chunks;u++)while(chain[u]){
     int bit=__builtin_ctzll(chain[u]);int i=64*u+bit;used=true;
     order[n]=i;upper[n++]=bound+1;
     chain[u]^=1ull<<bit;remaining[u]^=1ull<<bit;
     for(int z=u;z<chunks;z++)chain[z]&=~adjacency[i][z];
    }
    if(!used)break;
    bound++;
   }
   for(int p=n-1;p>=0;p--){
    if(upper[p]<need)return false;
    int i=order[p];if(need==1)return true;
    State child{};int count=0;
    for(int u=0;u<chunks;u++){child[u]=pool[u]&adjacency[i][u];count+=__builtin_popcountll(child[u]);}
    if(count>=need-1 && find(child,need-1))return true;
    pool[i/64]^=1ull<<(i%64);
   }
   return false;
  }
};
int main(){
 int n,m;std::cin>>n>>m;if(n>512)return 2;
 std::vector<Word> inner(n);std::vector<std::pair<Word,int>> ext(m);
 int k=0;for(auto& w:inner){int chosen;std::cin>>w>>chosen;k+=chosen;}
 for(auto& [w,b]:ext)std::cin>>w>>b;
 auto start=std::chrono::steady_clock::now();
 // Put the vertices with most compatible neighbors earlier in the greedy coloring order.
 std::vector<std::pair<int,Word>> degrees;
 for(auto w:inner){int deg=0;for(auto v:inner)deg+=__builtin_popcount(w&v)<=2;degrees.emplace_back(-deg,w);}
 std::sort(degrees.begin(),degrees.end());for(int i=0;i<n;i++)inner[i]=degrees[i].second;
 Clique graph(inner);std::set<int> released;
 for(auto [w,b]:ext){
  if(released.count(b))continue;
  State candidate{};
  for(int j=0;j<n;j++)if(__builtin_popcount(w&inner[j])<=2)candidate[j/64]|=1ull<<(j%64);
  if(graph.find(candidate,k))released.insert(b);
 }
 bool improvement=false;
 if(released.empty()){
  State all{};for(int j=0;j<n;j++)all[j/64]|=1ull<<(j%64);
  improvement=graph.find(all,k+1);
 }
 std::cout<<graph.nodes<<" 0 "<<improvement<<" "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
 for(auto b:released)std::cout<<" "<<b;
}
