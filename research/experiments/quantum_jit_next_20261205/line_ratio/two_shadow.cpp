#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using P=vector<int>;using U=uint64_t;
U mask(P const&p){U z=0;int n=p.size(),k=0;P pos(n);for(int i=0;i<n;i++)pos[p[i]]=i;for(int a=0;a<n;a++)for(int b=a+1;b<n;b++,k++)if(pos[a]>pos[b])z|=1ull<<k;return z;}
struct G{int cost;vector<U> m;};
int F(U a,U b){return 2*(__builtin_popcountll(a)+__builtin_popcountll(b))-__builtin_popcountll(a^b);}
int main(int argc,char**argv){int n=atoi(argv[1]);P p(n);iota(p.begin(),p.end(),0);vector<P>ps;vector<U>masks;vector<vector<G>>gs;
 do{ps.push_back(p);masks.push_back(mask(p));vector<G>row;
 for(int a=0;a<n-1;a++){int l=find(p.begin(),p.end(),a)-p.begin(),r=find(p.begin(),p.end(),a+1)-p.begin();if(l>r)swap(l,r);int g=r-l-1;G z;z.cost=g;
 for(int k=0;k<=g;k++){P q;for(int i=0;i<l;i++)q.push_back(p[i]);for(int i=l+1;i<=l+k;i++)q.push_back(p[i]);q.push_back(p[l]);q.push_back(p[r]);for(int i=l+k+1;i<r;i++)q.push_back(p[i]);for(int i=r+1;i<n;i++)q.push_back(p[i]);z.m.push_back(mask(q));}row.push_back(move(z));}
 gs.push_back(move(row));}while(next_permutation(p.begin(),p.end()));
 long long count=0;int worst=0;
 for(int i=0;i<(int)ps.size();i++)for(int j=i;j<(int)ps.size();j++)for(int a=0;a<n-1;a++){
  count++;auto &x=gs[i][a],&y=gs[j][a];int before=F(masks[i],masks[j]),need=x.cost+y.cost;int after=100000;
  for(U u:x.m)for(U v:y.m)after=min(after,F(u,v));
  if(need+after>before){cout<<"FAIL "<<n<<" gate "<<a<<" slack "<<before-need-after<<" count "<<count<<"\n";for(auto v:ps[i])cout<<v<<" ";cout<<"\n";for(auto v:ps[j])cout<<v<<" ";cout<<"\n";return 0;}
 }
 cout<<"PASS "<<n<<" "<<count<<"\n";
}
