#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <unordered_set>
using U=uint32_t;constexpr int N=5;constexpr U mask=31,id=(1u<<0)|(1u<<6)|(1u<<12)|(1u<<18)|(1u<<24);
U g(U m,int a,int b){return m^(((m>>(5*a))&31)<<(5*b));}
U tr(U m){U out=0;for(int i=0;i<N;i++)for(int j=0;j<N;j++)out|=((m>>(5*i+j))&1)<<(5*j+i);return out;}
void seq(U m,const std::vector<int8_t>&d){
 std::vector<int> path;while(m!=id){bool found=false;for(int a=0;a<N&&!found;a++)for(int b=0;b<N&&!found;b++)if(a!=b){U n=g(m,a,b);if(d[n]==d[m]-1){path.push_back(8*a+b);m=n;found=true;}}assert(found);}
 std::reverse(path.begin(),path.end());printf("[");for(size_t i=0;i<path.size();i++)printf("%s%d",i?",":"",path[i]);printf("]");
}
std::unordered_set<U> ball(U root,int radius){
 std::unordered_set<U>s={root};std::vector<U>layer={root};
 for(int k=0;k<radius;k++){std::vector<U>next;for(U m:layer)for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){U x=g(m,a,b);if(s.insert(x).second)next.push_back(x);}layer=std::move(next);}return s;
}
int main(){
 U target=6795938;
 // independent meet-in-middle exclusion, no use of full distance table
 auto a=ball(id,4),b=ball(target,5);for(U x:a)assert(!b.count(x));printf("{\"identity_ball4\":%zu,\"target_ball5\":%zu,\"intersection\":0}\n",a.size(),b.size());
 std::vector<int8_t>d(1u<<25,-1);std::vector<U>q={id};d[id]=0;
 for(size_t ix=0;ix<q.size();ix++){U m=q[ix];for(int a=0;a<N;a++)for(int b=0;b<N;b++)if(a!=b){U x=g(m,a,b);if(d[x]<0){d[x]=d[m]+1;q.push_back(x);}}}
 assert(q.size()==9999360&&d[target]==10);
 printf("{\"target\":%u,\"distance\":%d,\"path\":",target,d[target]);seq(target,d);printf("}\n");
 for(int arm=0;arm<2;arm++){U m=arm?tr(target):target;
  for(U w=1;w<=mask;w++){U best=m;int bd=d[m];U bv=0;
   for(U v=0;v<=mask;v++)if(!__builtin_parity(v&w)){U x=m;for(int i=0;i<N;i++)if(__builtin_parity(((m>>(5*i))&31)&v))x^=w<<(5*i);assert(d[x]>=0);if(d[x]<bd){bd=d[x];best=x;bv=v;}}
   assert(bd<=8);
   printf("{\"transpose\":%d,\"target\":%u,\"normal\":%u,\"v\":%u,\"completion\":%u,\"distance\":%d,\"path\":",arm,m,w,bv,best,bd);seq(best,d);printf("}\n");
  }
 }
}
