#include <array>
#include <iostream>
#include <vector>
#include <algorithm>
using namespace std;
struct S {
 array<int,81> g{},sol{}; array<int,9> R{},C{},B{}; int count=0; long long calls=0;
 int box(int i){return i/27*3+(i%9)/3;}
 bool insert(int i,int v){int m=1<<(v-1);auto p=box(i);if((R[i/9]|C[i%9]|B[p])&m)return false;g[i]=v;R[i/9]|=m;C[i%9]|=m;B[p]|=m;return true;}
 void erase(int i,int v){int m=1<<(v-1);g[i]=0;R[i/9]^=m;C[i%9]^=m;B[box(i)]^=m;}
 void dfs(){
  ++calls; int best=-1,mask=0,minc=10;
  for(int i=0;i<81;i++)if(g[i]==0){int m=511&~(R[i/9]|C[i%9]|B[box(i)]);int n=__builtin_popcount((unsigned)m);if(n==0)return;if(n<minc){best=i;mask=m;minc=n;if(n==1)break;}}
  if(best<0){if(count==0)sol=g;count++;return;}
  for(int m=mask;m && count<2;m&=m-1){int v=__builtin_ctz((unsigned)m)+1;bool ok=insert(best,v);if(!ok)abort();dfs();erase(best,v);}
 }
};
int main(){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 int n=0;if(!(cin>>n))return 1;
 for(int k=0;k<n;k++){
  S s;array<int,81> a;bool ok=true;for(int i=0;i<81;i++)cin>>a[i];
  for(int i=0;i<81;i++)if(a[i]&&!s.insert(i,a[i])){ok=false;break;}
  if(ok)s.dfs();
  cout<<s.count<<" "<<s.calls;for(int x:s.sol)cout<<" "<<x;cout<<"\n";
 }
}
