#include <array>
#include <vector>
#include <cstdint>
#include <cassert>
#include <iostream>
#include <fstream>
#include <algorithm>
#include <string>
using namespace std;
constexpr int N=5,S=1<<25;vector<pair<int,int>> edges;
uint32_t move(uint32_t s,pair<int,int> a){return s^(((s>>(N*a.first))&31u)<<(N*a.second));}
int main(int argc,char**argv){assert(argc==6);string mode(argv[1]),goal(argv[2]); if(mode=="ALL"){for(int i=0;i<N;i++)for(int j=0;j<N;j++)if(i!=j)edges.push_back({i,j});}else if(mode=="L"){for(int i=0;i<N-1;i++){edges.push_back({i,i+1});edges.push_back({i+1,i});}}else{assert(mode=="T"); edges={{0,1},{1,0},{1,2},{2,1},{1,3},{3,1},{3,4},{4,3}};}
 vector<uint8_t>dist(S,255);vector<uint32_t>q;q.reserve(10000000);array<int,N> p={0,1,2,3,4}; do{uint32_t root=0;for(int i=0;i<N;i++)root|=1u<<(i*N+p[i]);q.push_back(root);dist[root]=0;if(goal=="id")break;}while(next_permutation(p.begin(),p.end()));int numgoals=q.size();assert(numgoals==(goal=="id"?1:120));int diameter=0;
 for(size_t i=0;i<q.size();i++){auto s=q[i];for(auto a:edges){auto v=move(s,a);if(dist[v]==255){dist[v]=dist[s]+1;diameter=max(diameter,int(dist[v]));q.push_back(v);}}}assert(q.size()==9999360);ofstream out(argv[4],ios::binary);out.write(reinterpret_cast<char*>(dist.data()),dist.size());out.close();q.clear();vector<bool>seen(S,false);ifstream f(argv[3]);uint32_t x;while(f>>x){assert(dist[x]!=255&&!seen[x]);seen[x]=true;q.push_back(x);}int roots=q.size();assert(roots==228);for(size_t i=0;i<q.size();i++){auto s=q[i];for(auto a:edges){auto v=move(s,a);if(dist[v]+1==dist[s]&&!seen[v]){seen[v]=true;q.push_back(v);}}}ofstream u(argv[5],ios::binary);u.write(reinterpret_cast<char*>(q.data()),q.size()*4);cout<<mode<<" "<<goal<<" diameter "<<diameter<<" union "<<q.size()<<"\n";
}
