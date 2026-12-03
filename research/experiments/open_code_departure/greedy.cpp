#include <algorithm>
#include <iostream>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
int main(){
 vector<unsigned> words;unsigned x=63;
 while(x<(1u<<31)){int groups=0;for(int g=0;g<6;g++)groups+=!!(x & (31u<<(5*g)));if(groups<=2)words.push_back(x);unsigned low=x&-x,t=x+low;x=t+((t^x)/low>>2);}
 vector<vector<int>> conflict(words.size());
 for(int i=0;i<words.size();i++)for(int j=0;j<i;j++)if(__builtin_popcount(words[i]&words[j])>=3){conflict[i].push_back(j);conflict[j].push_back(i);}
 for(int seed=0;seed<64;seed++)for(int arm=0;arm<2;arm++){
  mt19937 rng(seed+20261203);vector<unsigned char> live(words.size(),1);vector<int> degree;for(auto &row:conflict)degree.push_back(row.size());
  vector<int> path;
  while(true){ vector<int> ties;int best=1e9;
   for(int i=0;i<words.size();i++)if(live[i]){int s=arm?degree[i]:0;if(s<best){best=s;ties.clear();}if(s==best)ties.push_back(i);}
   if(ties.empty())break;
   int chosen=ties[uniform_int_distribution<int>(0,ties.size()-1)(rng)];path.push_back(chosen);
   auto drop=[&](int v){if(!live[v])return;live[v]=0;for(int u:conflict[v])degree[u]--;};drop(chosen);for(int v:conflict[chosen])drop(v);
  }
  cout<<seed<<" "<<arm<<" "<<path.size();for(int i:path)cout<<" "<<words[i];cout<<"\n";
 }
}
