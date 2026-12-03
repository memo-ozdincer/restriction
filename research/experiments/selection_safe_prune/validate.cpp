#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <unordered_map>
#include <vector>
using Map=uint64_t;
#include "bound.hpp"
#include "lmc.hpp"
int main(){
 Map id=1+(1ULL<<7)+(1ULL<<14)+(1ULL<<21);
 std::unordered_map<Map,int> exact={{id,0}};std::vector<Map> queue={id};
 int lmc_tight=0,combined=0;int violations=0,stronger=0,tight=0,basic_tight=0;
 for(size_t i=0;i<queue.size();i++){
   auto m=queue[i];int d=exact.at(m),b=bound<4>(m,true),c=bound<4>(m,false);
   int l=lmc_bound<4>(m,transpose_map<4>(m));lmc_tight+=l==d;combined+=std::max(b,l)==d;
   violations+=b>d||l>d;stronger+=b>c;tight+=b==d;basic_tight+=c==d;
   for(int a=0;a<4;a++)for(int j=0;j<4;j++)if(a!=j){
     Map n=m^(((m>>(6*a))&63)<<(6*j));
     if(exact.emplace(n,d+1).second)queue.push_back(n);
   }
 }
 printf("{\"states\":%zu,\"violations\":%d,\"stronger\":%d,\"tight\":%d,\"ordinary_tight\":%d}\n",queue.size(),violations,stronger,tight,basic_tight);
 return violations||queue.size()!=20160||lmc_tight!=13684||combined!=15844;
}
