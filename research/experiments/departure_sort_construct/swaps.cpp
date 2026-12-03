// Exhaustive temporally unrestricted two-out/one-in search; bit zero is wire zero.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <vector>
using U=uint32_t;
struct Gate{int t,a,b;U mask;};
struct Edit{int t,a,b;};
U apply(U x,int a,int b,U m){return x^((0u-(((x>>a)&~(x>>b))&1u))&m);}
int main(int argc,char**){
 bool neutral=argc>1;
 int n,depth; if(scanf("%d%d",&n,&depth)!=2)return 1;
 std::vector<Gate> g;std::vector<int> end; std::vector<U> occ(depth);
 for(int t=0;t<depth;t++){int z;scanf("%d",&z);for(int j=0;j<z;j++){int a,b;scanf("%d%d",&a,&b);U m=(1u<<a)|(1u<<b);g.push_back({t,a,b,m});occ[t]|=m;}end.push_back(g.size());}
 int m; scanf("%d",&m);std::vector<U> pool(m);for(auto &v:pool)scanf("%u",&v);
 for(int i=0;i<(int)g.size();++i)for(int j=(neutral?i:i+1);j<(neutral?i+1:(int)g.size());++j){
  std::vector<U> masks(occ);masks[g[i].t]^=g[i].mask;if(j!=i)masks[g[j].t]^=g[j].mask;
  std::vector<Edit> edits;
  for(int t=0;t<depth;t++)for(int a=0;a<n;a++)if(!(masks[t]>>a&1))for(int b=a+1;b<n;b++)if(!(masks[t]>>b&1))edits.push_back({t,a,b});
  printf("%d %d %zu",i,j,edits.size());
  // First try the two deletion-specific witnesses before scanning the common pool.
  for(int l=-2;l<m&&!edits.empty();++l){
   int index=l<0?(l==-2?i:j)%m:l;U x=pool[index];
   U target=((1u<<__builtin_popcount(x))-1u)<<(n-__builtin_popcount(x));
   std::array<U,32> pre{};int q=0;
   for(int t=0;t<depth;t++){for(;q<end[t];q++)if(q!=i&&q!=j)x=apply(x,g[q].a,g[q].b,g[q].mask);pre[t]=x;}
   const bool good=(x==target);size_t old=edits.size();
   edits.erase(std::remove_if(edits.begin(),edits.end(),[&](const Edit &e){
    U s=pre[e.t];
    if(!((s>>e.a)&~(s>>e.b)&1u))return !good;
    s^=(1u<<e.a)|(1u<<e.b);
    for(int k=end[e.t];k<(int)g.size();++k)if(k!=i&&k!=j)s=apply(s,g[k].a,g[k].b,g[k].mask);
    return s!=target;
   }),edits.end());
   if(edits.size()!=old)printf(" %d",index);
  }
  printf(" :");for(auto e:edits)printf(" %d,%d,%d",e.t,e.a,e.b);puts("");
 }
}
