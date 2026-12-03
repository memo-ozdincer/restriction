#include <array>
#include <vector>
#include <cstdint>
#include <cassert>
#include <iostream>
#include <fstream>
#include <algorithm>
#include <chrono>
constexpr int N=5,G=20,S=1<<25;int src[G],dst[G];
uint32_t move(uint32_t s,int a){return s^(((s>>(N*src[a]))&31u)<<(N*dst[a]));}
int main(int argc,char**argv){assert(argc==4);auto t=std::chrono::steady_clock::now();int a=0;for(int i=0;i<N;i++)for(int j=0;j<N;j++)if(i!=j){src[a]=i;dst[a]=j;a++;}
 uint32_t root=0;for(int i=0;i<N;i++)root|=1u<<(i*N+i);std::vector<uint8_t>dist(S,255);std::vector<uint32_t>q;q.reserve(10000000);q.push_back(root);dist[root]=0;uint8_t max=0;
 for(size_t i=0;i<q.size();i++){auto s=q[i];for(int a=0;a<G;a++){auto v=move(s,a);if(dist[v]==255){dist[v]=dist[s]+1;max=std::max(max,dist[v]);q.push_back(v);}}}assert(q.size()==9999360);std::ofstream out(argv[2],std::ios::binary);out.write(reinterpret_cast<char*>(dist.data()),dist.size());out.close();std::cout<<"full "<<q.size()<<" maxdist "<<int(max)<<"\n";
 q.clear();std::vector<bool>seen(S,false);std::ifstream f(argv[1]);uint32_t x;while(f>>x){assert(dist[x]!=255&&!seen[x]);seen[x]=true;q.push_back(x);}assert(q.size()==100);for(size_t i=0;i<q.size();i++){auto s=q[i];for(int a=0;a<G;a++){auto v=move(s,a);if(dist[v]+1==dist[s]&&!seen[v]){seen[v]=true;q.push_back(v);}}}std::ofstream u(argv[3],std::ios::binary);u.write(reinterpret_cast<char*>(q.data()),q.size()*4);std::cout<<"union "<<q.size()<<" elapsed "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count()<<"\n";
}
