#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
using Map=uint64_t;
template<int N> constexpr Map identity(){Map x=0;for(int i=0;i<N;i++)x|=Map(1)<<(i*(N+1));return x;}
template<int N> int row(Map m,int i){return (m>>(i*N))&((1u<<N)-1);}
template<int N> Map transpose(Map m){Map x=0;for(int i=0;i<N;i++)for(int j=0;j<N;j++)x|=Map((m>>(i*N+j))&1)<<(j*N+i);return x;}
template<int N> Map invert(Map m){int a[N],v[N];for(int i=0;i<N;i++){a[i]=row<N>(m,i);v[i]=1<<i;}for(int j=0;j<N;j++){if(!(a[j]&(1<<j))){int p=j+1;while(!(a[p]&(1<<j)))++p;std::swap(a[p],a[j]);std::swap(v[p],v[j]);}for(int i=0;i<N;i++)if(i!=j&&(a[i]&(1<<j))){a[i]^=a[j];v[i]^=v[j];}}
Map x=0;for(int i=0;i<N;i++)x|=Map(v[i])<<(N*i);return x;}
template<int N> int bfjlmc(Map m, Map mt, Map im){
 int a[N],orig[N],edge_adj[N],vertex_adj[N],zm=0,zi=0;
 for(int i=0;i<N;i++){orig[i]=a[i]=row<N>(m,i);vertex_adj[i]=a[i]|row<N>(mt,i);edge_adj[i]=0;for(unsigned c=a[i];c;c&=c-1)edge_adj[i]|=row<N>(mt,__builtin_ctz(c));zm+=!(a[i]&(1<<i));zi+=!(row<N>(im,i)&(1<<i));}
 auto components=[](const int* adj){unsigned left=(1<<N)-1;int count=0;while(left){++count;unsigned f=left&-left;left^=f;while(f){unsigned nx=0;for(unsigned b=f;b;b&=b-1)nx|=adj[__builtin_ctz(b)];f=nx&left;left^=f;}}return count;};
 int v=components(vertex_adj),e=components(edge_adj);Map aux=(m&transpose<N>(im))^identity<N>();
 auto cp=[](Map x){bool odd[1<<N]={};int pairs=0,empty=0;for(int i=0;i<N;i++){int r=row<N>(x,i);if(!r)++empty;else{pairs+=odd[r];odd[r]^=1;}}return (N+2*empty+pairs)/3;};
 return N-v+std::max({N-std::min(cp(aux),cp(transpose<N>(aux)))+e-v,zm,zi});
}
template<int N> struct Oblig {
 int a[N],v[N],vid[N],initmask[N],finalmask[N],mult[N],changed=0,d=0;
 explicit Oblig(Map m){for(int i=0;i<N;i++){a[i]=row<N>(m,i);v[i]=a[i]^(1<<i);if(v[i])changed|=1<<i;}
 for(int i=0;i<N;i++){vid[i]=i;initmask[i]=finalmask[i]=0;for(int j=0;j<N;j++){if(v[i]==v[j]&&j<i)vid[i]=std::min(vid[i],vid[j]);if(v[i]==(1<<j))initmask[i]|=1<<j;if(v[i]==a[j])finalmask[i]|=1<<j;}}
 for(int i=0;i<N;i++) mult[i]=0;
 for(int i=0;i<N;i++)if(v[i]&&!(initmask[i]|finalmask[i]))mult[vid[i]]++;
 for(int i=0;i<N;i++)d+=mult[i]>0;
 }
 int r()const{return __builtin_popcount((unsigned)changed);}
 int old()const{return r()+(d+1)/2;}
 int multiplicity()const{int arr[N],k=0;for(int x:mult)if(x)arr[k++]=x;std::sort(arr,arr+k);int s=0,b=k;for(int j=0;j<=k;j++){b=std::min(b,std::max(s,k-j));if(j<k)s+=arr[j];}return r()+b;}
 bool order(int todo,int done,int U,int Z,int cap)const{
   if(!todo)return true;
   for(unsigned b=todo;b;b&=b-1){int i=__builtin_ctz(b);int bits=1<<i;
    int z=Z;
    if(!( (initmask[i]&(~done|U)) | (finalmask[i]&(done|U|~changed)) ))z|=1<<vid[i];
    if(__builtin_popcount((unsigned)z)>cap)continue;
    if(order(todo^bits,done|bits,U,z,cap))return true;
   }
   return false;
 }
 bool possible(int cap)const{
   if(cap<0)return false;
   if(cap>=r())return true;
   for(int U=changed;;U=(U-1)&changed){
    if(__builtin_popcount((unsigned)U)<=cap&&order(changed^U,0,U,0,cap))return true;
    if(!U)break;
   }
   return false;
 }
 int temporal(int lower=0)const{
   int lo=std::max(lower,multiplicity());
   for(int q=lo-r();q<=r();q++)if(possible(q))return r()+q;
   return 2*r(); // always feasible q=r; if supplied lower exceeded this direction, use max elsewhere
 }
};
