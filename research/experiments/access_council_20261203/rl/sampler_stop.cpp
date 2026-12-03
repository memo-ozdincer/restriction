#include <cmath>
#include <vector>
#include <array>
#include <algorithm>
#include <cstdint>
#include <cassert>
#include <limits>
using ld=long double;
static constexpr int MAXN=8;
struct Node {std::array<int,MAXN> child;ld z=1;std::array<ld,MAXN*MAXN> u{};Node(){child.fill(-1);}};
struct Tree {
 int n;std::array<ld,MAXN*MAXN> p{};std::vector<Node> tr;long long rec=0,draw=0;
 Tree(const double*logit,int n0,double temp):n(n0){
  for(int i=0;i<n;i++){double mx=*std::max_element(logit+i*n,logit+(i+1)*n);ld s=0;for(int j=0;j<n;j++){p[i*MAXN+j]=expl((ld)(logit[i*n+j]-mx)/temp);s+=p[i*MAXN+j];}for(int j=0;j<n;j++)p[i*MAXN+j]/=s;}
  newnode(0);
 }
 int newnode(int d){Node q;for(int i=d;i<n;i++)for(int a=0;a<n;a++)q.u[i*MAXN+a]=p[i*MAXN+a];tr.push_back(q);return (int)tr.size()-1;}
 void recompute(int idx,int d){
  rec++;Node&q=tr[idx];q.u.fill(0);q.z=0;
  if(d==n)return;  // blocked complete leaf only
  for(int a=0;a<n;a++){
   int k=q.child[a];ld wa=p[d*MAXN+a],z=k<0?1:tr[k].z,m=wa*z;q.z+=m;q.u[d*MAXN+a]=m;
   for(int i=d+1;i<n;i++)for(int b=0;b<n;b++)q.u[i*MAXN+b]+=wa*(k<0?p[i*MAXN+b]:tr[k].u[i*MAXN+b]);
  }
 }
 void insert(int idx,int d,const int64_t*act){
  if(d==n){recompute(idx,d);return;}
  int a=act[d],k=tr[idx].child[a];if(k<0){k=newnode(d+1);tr[idx].child[a]=k;}
  insert(k,d+1,act);recompute(idx,d);
 }
 int sample(const double*uniform,int64_t*out, double*marg,double*logmass){
  Node &root=tr[0];if(!(root.z>0))return -1;*logmass=(double)logl(root.z);
  for(int i=0;i<n;i++){ld s=0;for(int a=0;a<n;a++){marg[i*n+a]=(double)(root.u[i*MAXN+a]/root.z);s+=root.u[i*MAXN+a]/root.z;}if(fabsl(s-1)>1e-12L)return -2;}
  int idx=0;
  for(int d=0;d<n;d++){
   draw++;ld u=(ld)uniform[d]*(idx<0?1:tr[idx].z),cum=0;int a=n-1,last=-1;
   for(int j=0;j<n;j++){int k=idx<0?-1:tr[idx].child[j];ld m=p[d*MAXN+j]*(k<0?1:tr[k].z);if(m>0)last=j;cum+=m;if(u<cum){a=j;break;}if(j==n-1)a=last;}
   if(a<0)return -3;out[d]=a;
   if(idx>=0)idx=tr[idx].child[a];
  }
  if(idx>=0&&tr[idx].z==0)return -4;
  return 0;
 }
};
// mode 0 independent,1 failed-only,2 all. Two independent half-histories. y is consulted only after full action.
extern "C" int sampler(const double*logits,const double*uniform,const int64_t*y,int B,int G,int n,double temp,int mode,int64_t*acts,double*marg,uint8_t*rew,double*logmass,int64_t*counts){
 if(n>MAXN||G%2)return -5;counts[0]=counts[1]=counts[2]=0;int K=G/2;
 for(int j=0;j<B;j++)for(int half=0;half<2;half++){
  Tree T(logits+j*n*n,n,temp);
  for(int k=0;k<K;k++){
   int i=j*G+half*K+k;int code=T.sample(uniform+i*n,acts+i*n,marg+i*n*n,logmass+i);if(code)return code;
   bool good=true;for(int t=0;t<n;t++)if(acts[i*n+t]!=y[j*n+t])good=false;rew[i]=good;
   if(mode==2||(mode==1&&!good)){T.insert(0,0,acts+i*n);counts[2]++;}
  }
  counts[0]+=T.rec;counts[1]+=T.draw;
 }
 return 0;
}
// Physically stop each root at first accepted full output, padding untouched.
// counts[0]=recomputes, [1]=row draws, [2]=excluded, [3]=actual proposals.
extern "C" int sampler_stop(const double*logits,const double*uniform,const int64_t*y,int B,int G,int n,double temp,int mode,int64_t*acts,uint8_t*rew,double*logmass,int64_t*lengths,int64_t*counts){
 if(n>MAXN||G%2)return -5;
 counts[0]=counts[1]=counts[2]=counts[3]=0;int K=G/2;
 for(int j=0;j<B;j++){
  lengths[j]=0;bool found=false;
  for(int half=0;half<2&&!found;half++){
   Tree T(logits+j*n*n,n,temp);
   std::array<double,MAXN*MAXN> marginal{};
   for(int k=0;k<K&&!found;k++){
    int i=j*G+half*K+k;int code=T.sample(uniform+i*n,acts+i*n,marginal.data(),logmass+i);if(code)return code;
    counts[3]++;lengths[j]++;
    bool good=true;for(int t=0;t<n;t++)if(acts[i*n+t]!=y[j*n+t])good=false;
    rew[i]=good;found=good;
    if(mode==1&&!good){T.insert(0,0,acts+i*n);counts[2]++;}
   }
   counts[0]+=T.rec;counts[1]+=T.draw;
  }
 }
 return 0;
}
