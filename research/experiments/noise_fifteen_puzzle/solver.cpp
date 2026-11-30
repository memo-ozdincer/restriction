#include <algorithm>
#include <array>
#include <cstdint>
#include <deque>
#include <iostream>
#include <vector>
using namespace std;
using Board=array<int,16>;
int nxt[16][4];
struct DB{
 int k;vector<int> ids;vector<uint8_t> dist;
 DB(vector<int> a):k(a.size()),ids(a),dist(1u<<(4*(k+1)),255){int g=15;for(int i=0;i<k;i++)g|=(ids[i]-1)<<(4*(i+1));deque<int> q;q.push_back(g);dist[g]=0;while(!q.empty()){int u=q.front();q.pop_front();int z=u&15;int h=dist[u];for(int x:nxt[z]){if(x<0)continue;int v=(u&~15)|x,c=0;for(int i=1;i<=k;i++)if(((u>>(4*i))&15)==x){v=(v&~(15<<(4*i)))|(z<<(4*i));c=1;break;}if(h+c<dist[v]){dist[v]=h+c;if(c)q.push_back(v);else q.push_front(v);}}}}
 int h(const array<int,16>& p)const{int key=p[0];for(int i=0;i<k;i++)key|=p[ids[i]]<<(4*(i+1));return dist[key];}
};
vector<DB> dbs;int expanded,limit;vector<int> path;
int heuristic(const array<int,16>&p){int h=0;for(auto &d:dbs)h+=d.h(p);return h;}
int dfs(Board &b,array<int,16>&p,int z,int g,int bound,int prev){int h=heuristic(p),f=g+h;if(f>bound)return f;if(h==0)return -1;if(expanded>=limit)return -2;expanded++;int minv=1000;for(int a=0;a<4;a++){if(prev>=0&&a==(prev^1))continue;int x=nxt[z][a];if(x<0)continue;int t=b[x];swap(b[z],b[x]);p[0]=x;p[t]=z;path.push_back(a);int r=dfs(b,p,x,g+1,bound,a);swap(b[z],b[x]);p[0]=z;p[t]=x;if(r==-1)return r;path.pop_back();if(r==-2)return r;minv=min(minv,r);}return minv;}
int main(){for(int i=0;i<16;i++){int r=i/4,c=i%4;nxt[i][0]=r?i-4:-1;nxt[i][1]=r<3?i+4:-1;nxt[i][2]=c?i-1:-1;nxt[i][3]=c<3?i+1:-1;}dbs.emplace_back(vector<int>{1,2,3,4});dbs.emplace_back(vector<int>{5,6,7,8});dbs.emplace_back(vector<int>{9,10,11,12});dbs.emplace_back(vector<int>{13,14,15});int id;while(cin>>id){Board b;array<int,16> p;for(int i=0;i<16;i++){cin>>b[i];p[b[i]]=i;}int h=heuristic(p);expanded=0;path.clear();limit=1000000;int bound=h;bool solved=false;while(expanded<limit){int r=dfs(b,p,p[0],0,bound,-1);if(r==-1){solved=true;break;}if(r==-2)break;bound=r;}cout<<id<<" "<<h<<" "<<solved<<" "<<expanded<<" "<<(solved?bound:-1);if(solved)for(int a:path)cout<<" "<<a;cout<<"\n";}}
