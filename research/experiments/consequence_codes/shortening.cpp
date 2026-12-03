#include <algorithm>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using Word=uint64_t;
struct Components{
 std::vector<int> parent;
 explicit Components(int n):parent(n){std::iota(parent.begin(),parent.end(),0);}
 int root(int i){return i==parent[i]?i:parent[i]=root(parent[i]);}
 void link(int a,int b){parent[root(a)]=root(b);}
};
int main(int argc,char**argv){
 int n=atoi(argv[1]), w=atoi(argv[2]), d=atoi(argv[3]),limit=w-d/2;
 std::vector<Word> words;Word v;while(std::cin>>v)words.push_back(v);
 for(int step=0;step<5;step++){
  std::vector<int> degree(n);
  for(auto x:words)for(int p=0;p<n;p++)degree[p]+=(x>>p)&1;
  int old=*std::min_element(degree.begin(),degree.end()),best=old,besta=-1,bestb=-1,support=0;
  std::vector<Word> next;
  for(int a=0;a<n;a++)for(int b=0;b<a;b++){
   Word bit=1ull<<a, other=1ull<<b,mask=bit|other;
   std::vector<int> active;
   for(int i=0;i<(int)words.size();i++)if(__builtin_popcountll(words[i]&mask)==1)active.push_back(i);
   Components c(active.size());
   for(int i=0;i<(int)active.size();i++)for(int j=0;j<i;j++)
    if(__builtin_popcountll(words[active[i]]&words[active[j]]&~mask)==limit)c.link(i,j);
   std::vector<int> delta(active.size());
   for(int i=0;i<(int)active.size();i++)delta[c.root(i)]+=(words[active[i]]&bit)?1:-1;
   int da=degree[a],db=degree[b];
   for(int z:delta){if(z>0)da-=z;else db+=z;}
   if(std::min(da,db)<best){
    bool pa=da<=db;best=std::min(da,db);besta=pa?a:b;bestb=pa?b:a;next=words;support=0;
    for(int i=0;i<(int)active.size();i++)if(pa?delta[c.root(i)]>0:delta[c.root(i)]<0){next[active[i]]^=mask;support++;}
   }
  }
  std::cout<<"step "<<old<<" "<<best<<" "<<besta<<" "<<bestb<<" "<<support<<"\n";
  if(next.empty())break;
  words=std::move(next);
 }
 std::cout<<"end";for(auto x:words)std::cout<<" "<<x;std::cout<<"\n";
}
