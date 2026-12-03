#include <vector>
#include <unordered_map>
#include <unordered_set>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <cassert>
#include <algorithm>
using namespace std;
using U=uint64_t;using D=unordered_map<U,uint8_t>;
vector<pair<int,int>>act;
U move(U x,pair<int,int>a){return x^(((x>>(a.first*8))&255ull)<<(a.second*8));}
D bfs(U r,int d){D m;vector<U>q={r};m[r]=0;m.reserve(100000);for(size_t i=0;i<q.size();++i){U x=q[i];int dx=m[x];if(dx==d)continue;for(auto a:act){U y=move(x,a);if(!m.count(y)){m[y]=dx+1;q.push_back(y);}}}return m;}
void back(U x,const D&dm,int dd,int goal_dist,D&all){auto it=all.find(x);if(it!=all.end()){assert(it->second==goal_dist);}else all[x]=goal_dist;;if(!dd)return;for(auto a:act){auto y=move(x,a);auto i=dm.find(y);if(i!=dm.end()&&i->second==dd-1)back(y,dm,dd-1,goal_dist+1,all);}}
void tail(U x,const D&dt,int dd,D&all){auto it=all.find(x);if(it!=all.end()){assert(it->second==dd);}else all[x]=dd;if(!dd)return;for(auto a:act){auto y=move(x,a);auto i=dt.find(y);if(i!=dt.end()&&i->second==dd-1)tail(y,dt,dd-1,all);}}
int main(int argc,char**argv){assert(argc==3);for(int i=0;i<8;i++)for(int j=0;j<8;j++)if(i!=j)act.push_back({i,j});U I=0;for(int i=0;i<8;i++)I|=1ull<<(9*i);D dt=bfs(I,3);D all;ifstream f(argv[1]);U r;int c=0;while(f>>r){D dr=bfs(r,3);int best=7;vector<U>meet;for(auto [x,d]:dr){auto j=dt.find(x);if(j==dt.end())continue;int v=d+j->second;if(v<best){meet.clear();best=v;}if(v==best)meet.push_back(x);}assert(best<=6);for(U x:meet){back(x,dr,dr[x],dt[x],all);tail(x,dt,dt[x],all);}c++;}assert(c==168);ofstream o(argv[2]);for(auto [s,d]:all)o<<s<<" "<<int(d)<<"\n";cerr<<"reverse-radius3 "<<dt.size()<<" union shortest "<<all.size()<<"\n";}
