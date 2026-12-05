#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
int main(){
 int n,C,N;cin>>n>>C>>N;
 vector<int>fact(n+1,1);for(int i=1;i<=n;i++)fact[i]=i*fact[i-1];assert(N==fact[n]);
 vector<int>F(N);for(int &v:F){cin>>v;assert(cin&&v>=0);}assert(F[0]==0);
 auto rank=[&](const vector<int>&p){int r=0;for(int i=0;i<n;i++){int c=0;for(int j=i+1;j<n;j++)c+=p[j]<p[i];r+=c*fact[n-i-1];}return r;};
 vector<int>p(n);iota(p.begin(),p.end(),0);
 long long references=0,gates=0,unaries=0;
 for(int i=0;i<N;i++){
  for(int a=0;a<n-1;a++){
   int l=find(p.begin(),p.end(),a)-p.begin(),r=find(p.begin(),p.end(),a+1)-p.begin();
   auto q=p;swap(q[l],q[r]);assert(F[rank(q)]<=F[i]+C);references++;
   if(l>r)swap(l,r);
   int g=r-l-1;if(!g)continue;gates++;
   bool ok=false;
   for(int k=0;k<=g;k++){
    q.clear();
    for(int j=0;j<l;j++)q.push_back(p[j]);
    for(int j=l+1;j<=l+k;j++)q.push_back(p[j]);
    q.push_back(p[l]);q.push_back(p[r]);
    for(int j=l+k+1;j<r;j++)q.push_back(p[j]);
    for(int j=r+1;j<n;j++)q.push_back(p[j]);
    if(F[rank(q)]+g<=F[i]){ok=true;break;}
   }
   assert(ok);
  }
  for(int a:{0,n-1}){int l=find(p.begin(),p.end(),a)-p.begin();int g=abs(a-l);auto q=p;q.erase(q.begin()+l);q.insert(q.begin()+a,a);assert(F[rank(q)]+g<=F[i]);unaries++;}
  bool more=next_permutation(p.begin(),p.end());assert(more==(i+1<N));
 }
 cout<<"{\"n\":"<<n<<",\"C\":"<<C<<",\"N\":"<<N<<",\"reference_checks\":"<<references<<",\"gate_checks\":"<<gates<<",\"unary_checks\":"<<unaries<<"}\n";
}
