#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <set>
#include <unordered_set>
#include <vector>
using Word=uint32_t;
using State=std::array<uint64_t,4>;
struct Hash {size_t operator()(const State& s) const{size_t h=0;for(auto v:s)h^=v+0x9e3779b97f4a7c15ull+(h<<6)+(h>>2);return h;}};
int main(){
 int nin,nout;std::cin>>nin>>nout;if(nin>256)return 2;
 std::vector<Word> words(nin+nout);std::vector<int> blockers(nin+nout);
 State initial{};
 for(int i=0;i<nin+nout;i++){
  std::cin>>words[i]>>blockers[i];
  if(i<nin && blockers[i])initial[i/64]|=1ull<<(i%64);
 }
 std::vector<State> intersections(words.size());
 for(int i=0;i<(int)words.size();i++)for(int j=0;j<nin;j++)if(__builtin_popcount(words[i]&words[j])>=3)
  intersections[i][j/64]|=1ull<<(j%64);
 std::vector<State> queue={initial};std::unordered_set<State,Hash> seen={initial};
 std::set<int> release;
 long edges=0;bool free=false;
 auto start=std::chrono::steady_clock::now();
 for(size_t pos=0;pos<queue.size()&&release.empty()&&!free;pos++){
  const auto state=queue[pos];
  for(int i=nin;i<(int)words.size();i++){
   bool covered=false;for(int u=0;u<4;u++)covered|=bool(state[u]&intersections[i][u]);
   if(!covered)release.insert(blockers[i]);
  }
  if(!release.empty())break;
  for(int i=0;i<nin;i++){
   if(state[i/64]&(1ull<<(i%64)))continue;
   int j=-1;
   for(int u=0;u<4;u++){
    auto hits=state[u]&intersections[i][u];
    if(hits==0)continue;
    if(j>=0 || (hits&(hits-1))){j=-2;break;}
    j=64*u+__builtin_ctzll(hits);
   }
   if(j==-2)continue;
   if(j==-1){free=true;break;}
   auto next=state;next[i/64]^=1ull<<(i%64);next[j/64]^=1ull<<(j%64);
   edges++;if(seen.insert(next).second)queue.push_back(next);
  }
 }
 std::cout<<seen.size()<<" "<<edges<<" "<<free<<" "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
 for(auto i:release)std::cout<<" "<<i;
}
