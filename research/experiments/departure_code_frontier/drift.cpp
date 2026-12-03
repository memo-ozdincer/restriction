#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <string>
#include <vector>
using U=uint32_t;
static std::vector<U> seed;
static int pc(U w){return __builtin_popcount(w);}
struct Word{U w;int movers;};
struct Node{int index;U options;};
// Push one old point off each forced word, keeping all of its remaining six.
bool fit(std::vector<Node>& ns,std::vector<U>& shifts,unsigned depth,uint64_t& calls){
 ++calls;
 if(depth==ns.size())return true;
 unsigned best=depth;
 for(unsigned z=depth+1;z<ns.size();z++)if(pc(ns[z].options)<pc(ns[best].options))best=z;
 std::swap(ns[best],ns[depth]);
 int i=ns[depth].index;U choices=ns[depth].options;
 for(;choices;choices&=choices-1){
  U drop=choices&-choices;bool ok=true;std::vector<U> save;
  for(unsigned t=depth+1;t<ns.size();t++){
   int j=ns[t].index;save.push_back(ns[t].options);
   U shared=seed[i]&seed[j];
   if(pc(shared)==2 && !(shared&drop))ns[t].options&=shared;
   if(!ns[t].options){ok=false;break;}
  }
  shifts[i]=drop;
  if(ok&&fit(ns,shifts,depth+1,calls))return true;
  for(unsigned t=0;t<save.size();t++)ns[depth+1+t].options=save[t];
  shifts[i]=0;
 }
 std::swap(ns[best],ns[depth]);return false;
}
bool attempt(const std::vector<U>& extra,std::vector<U>& shifts,uint64_t& calls){
 std::vector<Node> nodes;
 for(unsigned i=0;i<seed.size();i++){
  U options=seed[i];bool forced=false;
  for(U w:extra){U shared=w&seed[i];
   if(pc(shared)>3)return false;
   if(pc(shared)==3){options&=shared;forced=true;}
  }
  if(!options)return false;
  if(forced)nodes.push_back({int(i),options});
 }
 return fit(nodes,shifts,0,calls);
}
int main(int argc,char** argv){
 std::ifstream f("seed.txt");std::string line;
 while(f>>line){U s=0;for(int i=0;i<28;i++)if(line[i]=='1')s|=1u<<i;seed.push_back(s);}
 std::vector<Word> pool;int least=40;
 for(U w=127;w<(1u<<28);){
  const U low=w&-w,next=w+low;U x=w;w=next|(((next^w)/low)>>2);
  bool ok=true;int c=0;
  for(U s:seed){int overlap=pc(s&x);if(overlap>3){ok=false;break;}c+=(overlap==3);}
  if(ok){pool.push_back({x,c});least=std::min(least,c);}
 }
 if(argc>1 && std::string(argv[1])=="all-singles"){
  uint64_t calls=0;unsigned hits=0;
  for(auto x:pool){std::vector<U> edits(seed.size(),0);if(attempt({x.w},edits,calls))++hits;}
  std::cout<<pool.size()<<" "<<hits<<" "<<calls<<"\n";return 0;
 }
 for(int arm=0;arm<2;arm++){
  std::vector<U> words;for(auto x:pool)if(!arm||x.movers<=least+2)words.push_back(x.w);
  for(int k=1;k<=3;k++){
   std::mt19937 rng(20261203+10*arm+k);std::uniform_int_distribution<unsigned> choose(0,words.size()-1);
   unsigned n=0,compatible=0,hit=0;uint64_t calls=0;std::vector<U> witness,edits;
   for(;n<80000;n++){
    std::vector<U> proposed;bool legal=true;
    for(int i=0;i<k;i++){U w=words[choose(rng)];for(auto s:proposed)if(pc(s&w)>2)legal=false;proposed.push_back(w);}
    if(!legal)continue;
    ++compatible;std::vector<U> shifts(seed.size(),0);
    if(attempt(proposed,shifts,calls)){
     hit++;if(witness.empty()){witness=proposed;edits=shifts;}
     if(k==3){++n;break;}
    }
   }
   std::cout<<arm<<" "<<k<<" "<<words.size()<<" "<<least<<" "<<n<<" "<<compatible<<" "<<hit<<" "<<calls;
   for(auto s:witness)std::cout<<" "<<s;
   for(auto s:edits)std::cout<<" "<<s;
   std::cout<<std::endl;
   if(k==3&&hit)return 0;
  }
 }
}
