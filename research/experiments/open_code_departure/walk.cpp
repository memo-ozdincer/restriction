#include <algorithm>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <string>
#include <vector>
using namespace std;
int main(int argc,char**argv){
 int seed=stoi(argv[1]),relaxed=stoi(argv[2]),budget=stoi(argv[3]);mt19937 rng(seed);
 string s;getline(cin,s);vector<unsigned> c,w;
 while(cin>>s)c.push_back(stoul(s,nullptr,16));
 unsigned x=63;while(x<(1u<<31)){w.push_back(x);unsigned b=x&-x,t=x+b;x=t+((t^x)/b>>2);}
 vector<unsigned char> bad(w.size());
 for(unsigned v:c)for(int i=0;i<int(w.size());i++)bad[i]+=__builtin_popcount(v&w[i])>2;
 vector<unsigned> orig=c;sort(orig.begin(),orig.end());
 for(int t=0;t<budget;t++){
   vector<int> zero,one,two; one.reserve(512);two.reserve(2048);
   for(int i=0;i<int(w.size());i++){
     if(bad[i]>2)continue;
     if(!bad[i])zero.push_back(i);
     else if(bad[i]==2)two.push_back(i);
     else if(find(c.begin(),c.end(),w[i])==c.end())one.push_back(i);
   }
   bool depart=relaxed&&c.size()==159&&uniform_int_distribution<int>(0,9)(rng)==0;
   const auto&pool=!zero.empty()?zero:((depart&&!two.empty())?two:one);
   if(pool.empty())break;
   unsigned v=w[pool[uniform_int_distribution<int>(0,pool.size()-1)(rng)]];
   vector<unsigned> retained,removed;
   for(auto u:c){if(__builtin_popcount(v&u)>2)removed.push_back(u);else retained.push_back(u);}
   for(unsigned u:removed)for(int i=0;i<int(w.size());i++)bad[i]-=__builtin_popcount(u&w[i])>2;
   for(int i=0;i<int(w.size());i++)bad[i]+=__builtin_popcount(v&w[i])>2;
   retained.push_back(v);c=move(retained);
   int replaced=count_if(c.begin(),c.end(),[&](unsigned u){return !binary_search(orig.begin(),orig.end(),u);});
   cout<<t<<" "<<c.size()<<" "<<replaced<<" "<<one.size()<<" "<<zero.size()<<" "<<v;
   for(unsigned u:removed)cout<<" "<<u;
   cout<<"\n";
   if(c.size()==160)break;
 }
}
