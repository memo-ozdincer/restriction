#include <cassert>
#include <random>
#define main historical_main
#include "../../selection_safe_prune/six.cpp"
#undef main
struct Proj {
 vector<int8_t> dist;array<array<array<int,64>,6>,15> lut{};array<array<int,6>,15> order{};
 double setup;
 Proj():dist(1u<<24,-1){
  auto st=chrono::steady_clock::now();uint32_t id=0;for(int i=0;i<4;i++)id|=1u<<(5*i);
  vector<uint32_t> q={id};q.reserve(13124160);dist[id]=0;for(size_t j=0;j<q.size();j++){
   auto x=q[j];for(int a=0;a<6;a++)for(int b=0;b<6;b++)if(a!=b){auto y=x^(((x>>(4*a))&15)<<(4*b));if(dist[y]<0){dist[y]=dist[x]+1;q.push_back(y);}}
  }
  assert(q.size()==13124160);
  int k=0;for(unsigned s=0;s<64;s++)if(__builtin_popcount(s)==4){
   int x=0;for(int i=0;i<6;i++)if(s>>i&1)order[k][x++]=i;for(int i=0;i<6;i++)if(!(s>>i&1))order[k][x++]=i;
   for(int i=0;i<6;i++)for(int v=0;v<64;v++){
    int z=0;for(int j=0;j<4;j++)z|=((v>>order[k][j])&1)<<j;
    lut[k][i][v]=z<<(4*i);
   }
   k++;
  }assert(k==15);
  setup=chrono::duration<double>(chrono::steady_clock::now()-st).count();
 }
 int b(Map m,int cap=100) const{
  int best=0;
  for(int k=0;k<15;k++){unsigned z=0;for(int i=0;i<6;i++)z|=lut[k][i][(m>>(6*order[k][i]))&63];best=max(best,int(dist[z]));if(best>cap)return best;}
  return best;
 }
};
struct Counters {Stats st;long long proj=0,prune=0;};
bool searchp(Map m,int budget,int prev,const Ball&ball,const Proj&pr,Counters&co,Seq&w,bool use){
 ++co.st.nodes;
 if(prune_budget(m,budget,8,co.st)){co.st.excluded++;return false;}
 if(use&&budget>4){++co.proj;if(pr.b(m,budget)>budget||pr.b(transpose_map<6>(m),budget)>budget){++co.prune;return false;}}
 if(budget<=4){
  ++co.st.lookups;auto it=ball.find(m);if(it==ball.end()||it->second.depth>budget)return false;
  w.clear();while(m!=identity){int g=ball.at(m).gate;w.push_back(g);m=apply(m,g/8,g%8);}reverse(w.begin(),w.end());return true;
 }
 for(int c=0;c<6;c++)for(int t=0;t<6;t++)if(c!=t){
  int g=8*c+t;if(g==prev||(g<prev&&c!=prev%8&&t!=prev/8))continue;
  if(searchp(apply(m,c,t),budget-1,g,ball,pr,co,w,use)){w.push_back(g);return true;}
 }return false;
}
int main(){
 Proj pr;Ball ball=build();mt19937 gen(20261205);printf("SETUP %.6f %zu\n",pr.setup,ball.size());fflush(stdout);
 for(int caseid=0;caseid<128;caseid++){
  int cap=caseid<64?8:10;Map m=identity;for(int j=0;j<cap;j++){int c=gen()%6,t=gen()%5;if(t>=c)t++;m=apply(m,c,t);}
  int base=max(bound<6>(m,true),lmc_bound<6>(m,transpose_map<6>(m))),p=max(pr.b(m),pr.b(transpose_map<6>(m)));
  int d[2]={};double sec[2];Counters co[2];Seq w[2];
  // same branch order / separate fresh caches; alternate arm order
  for(int arm=0;arm<2;arm++){
   int u=arm^(caseid%2);lmc_cache.clear();auto st=chrono::steady_clock::now();
   for(int b=base;b<=cap;b++){if(searchp(m,b,-1,ball,pr,co[u],w[u],u)){d[u]=w[u].size();break;}}
   sec[u]=chrono::duration<double>(chrono::steady_clock::now()-st).count();
   Map x=identity;for(int g:w[u])x=apply(x,g/8,g%8);assert(x==m);
  }
  assert(d[0]==d[1]&&p<=d[0]&&base<=d[0]);
  printf("{\"id\":%d,\"map\":%llu,\"cap\":%d,\"distance\":%d,\"base\":%d,\"projection\":%d,\"nodes\":[%llu,%llu],\"seconds\":[%.8f,%.8f],\"projection_calls\":%lld,\"projection_prunes\":%lld,\"path\":[",caseid,(unsigned long long)m,cap,d[0],base,p,(unsigned long long)co[0].st.nodes,(unsigned long long)co[1].st.nodes,sec[0],sec[1],co[1].proj,co[1].prune);for(size_t j=0;j<w[0].size();j++)printf("%s%d",j?",":"",w[0][j]);printf("]}\n");fflush(stdout);
 }
}
