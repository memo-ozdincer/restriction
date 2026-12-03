#include <array>
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <string>
#include <vector>
int main(){
 std::ifstream f("seed.txt"); std::string line; std::vector<uint32_t> seed;
 while(f>>line){uint32_t s=0;for(int i=0;i<28;i++) if(line[i]=='1')s|=1u<<i;seed.push_back(s);}
 for(int col: {0,25,26,27}){
  uint32_t left=1u<<col, right=1u<<28; std::vector<uint32_t> touch,untouch;
  for(auto s:seed) if(s&left)touch.push_back(s^left);else untouch.push_back(s);
  struct Candidate {uint32_t w; unsigned bad_l,bad_r;};
  std::vector<Candidate> potential;
  for(uint32_t w=127;w<(1u<<29);){
   uint32_t bit=w&-w, next=w+bit, current=w; w=next|(((next^w)/bit)>>2);
   bool possible=true; for(auto s:untouch) if(__builtin_popcount(s&current)>2){possible=false;break;}
   if(!possible)continue;
   unsigned l=0,r=0;
   for(unsigned j=0;j<touch.size();j++){
    int base=__builtin_popcount(touch[j]&current);
    if(base>2){possible=false;break;}
    if(base==2){if(current&left)l|=1u<<j;if(current&right)r|=1u<<j;}
   }
   if(possible&&!(l&r))potential.push_back({current,l,r});
  }
  for(unsigned mask=0;mask<(1u<<(touch.size()-1));mask++){
   std::vector<uint32_t> ws;
   for(auto x:potential) if(!(x.bad_l & ~mask)&&!(x.bad_r & mask)) ws.push_back(x.w);
   int pairs=0,triples=0; std::array<uint32_t,3> example{};
   for(unsigned i=0;i<ws.size();i++) for(unsigned j=0;j<i;j++) if(__builtin_popcount(ws[i]&ws[j])<=2){
     ++pairs;
     for(unsigned k=0;k<j;k++) if(__builtin_popcount(ws[i]&ws[k])<=2&&__builtin_popcount(ws[j]&ws[k])<=2){
      if(!triples++)example={ws[i],ws[j],ws[k]};
     }
   }
   std::cout<<col<<" "<<mask<<" "<<ws.size()<<" "<<pairs<<" "<<triples;
   for(auto w:example) std::cout<<" "<<w;std::cout<<"\n";
  }
 }
}
