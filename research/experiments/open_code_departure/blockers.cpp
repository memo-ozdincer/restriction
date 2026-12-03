#include <iostream>
#include <string>
#include <vector>
int main(){
 std::string s;std::getline(std::cin,s);std::vector<unsigned> code;
 while(std::cin>>s)code.push_back(std::stoul(s,nullptr,16));
 unsigned x=63;while(x<(1u<<31)){
   std::vector<int> ids;
   for(int i=0;i<code.size();i++)if(__builtin_popcount(code[i]&x)>2)ids.push_back(i);
   if(ids.size()<=6){std::cout<<x;for(int i:ids)std::cout<<" "<<i;std::cout<<"\n";}
   unsigned b=x & -x,t=x+b; x=t+((t^x)/b>>2);
 }
}
