#include <iostream>
#include <algorithm>
#include <string>
#include <vector>
int main(int argc,char**argv){
 std::vector<int> mobile;
 for(int j=1;j<argc;j++)mobile.push_back(std::stoi(argv[j]));
 std::string s;getline(std::cin,s);std::vector<unsigned> words;
 while(std::cin>>s)words.push_back(std::stoul(s,nullptr,16));
 unsigned x=63;while(x<(1u<<31)){
   int blocker=-1;
   for(int i=0;i<words.size();i++)if(std::find(mobile.begin(),mobile.end(),i)==mobile.end()&&__builtin_popcount(x&words[i])>2){
     if(blocker!=-1){blocker=-2;break;}blocker=i;
   }
   if(blocker!=-2)std::cout<<x<<" "<<blocker<<"\n";
   unsigned b=x&-x,t=x+b;x=t+((t^x)/b>>2);
 }
}
