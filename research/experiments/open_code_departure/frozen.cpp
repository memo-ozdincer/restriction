#include <iostream>
#include <vector>
int main(){std::vector<unsigned> fixed;unsigned v;while(std::cin>>v)fixed.push_back(v);
 unsigned x=63;while(x<(1u<<31)){int hit=0;
 for(auto w:fixed)if(__builtin_popcount(w&x)>2&&++hit>2)break;
 if(hit<=2)std::cout<<x<<"\n";
 unsigned b=x&-x,t=x+b;x=t+((t^x)/b>>2);
 }}
