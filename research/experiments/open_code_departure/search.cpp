#include <algorithm>
#include <array>
#include <cmath>
#include <functional>
#include <iostream>
#include <random>
#include <vector>
using State=std::array<std::array<int,12>,6>;
struct Edge {int a,b,i,j,extra;};
int pc(int x){return __builtin_popcount((unsigned)x);}
int main(int argc,char**argv){
 int seed=std::stoi(argv[1]); std::mt19937 rng(seed);
 auto draw=[&](int n){return std::uniform_int_distribution<int>(0,n-1)(rng);};
 std::vector<Edge> es; int next[6]{},nextIn[6]{},nextOut[6]{};
 for(int a=0;a<6;a++)for(int delta:{1,2}){
   int b=(a+delta)%6;
   es.push_back({a,b,8+nextOut[a]++,10+nextIn[b]++,1});
 }
 for(int a=0;a<6;a++)for(int b=a+1;b<6;b++){
   int d=std::min(b-a,6-(b-a));
   for(int k=0;k<1+(d==1||d==3);k++)
       es.push_back({a,b,next[a]++,next[b]++,0});
 }
 std::vector<std::pair<int,int>> deps;
 for(int i=0;i<int(es.size());i++)for(int j=0;j<i;j++){
  auto a=es[i],b=es[j];
  if ((a.a==b.a&&a.b==b.b)||(a.a==b.b&&a.b==b.a)) deps.emplace_back(i,j);
 }
 auto mask=[&](const State&s,int i){auto e=es[i];return (s[e.a][e.i]<<(5*e.a))|(s[e.b][e.j]<<(5*e.b))|(int(e.extra)<<30);};
 auto errors=[&](const State&s){int res=0;for(auto [i,j]:deps)res+=std::max(0,pc(mask(s,i)&mask(s,j))-2);return res;};
 auto write=[&](const State&s,int cost,int step){std::cout<<seed<<" "<<step<<" "<<cost;for(int i=0;i<int(es.size());i++)std::cout<<" "<<mask(s,i);std::cout<<"\n"<<std::flush;};
 int best=100; State s{};
 for(int r=0;r<12;r++){
   for(auto &row:s){
     row[8]=7;row[9]=25;row[10]=10;row[11]=20;
     int idx=0; for(int m=0;m<32;m++)if(pc(m)==3&&m!=7&&m!=25)row[idx++]=m;
     std::shuffle(row.begin(),row.begin()+8,rng);
   }
   int cost=errors(s); if(r==0)write(s,cost,0);
   for(int t=0;t<100000;t++){
     int v=draw(6),kind=draw(12);
     auto old=s[v];auto &a=s[v];
     if(kind<8)std::swap(a[draw(8)],a[draw(8)]);
     else if(kind==8)std::swap(a[8],a[9]);
     else if(kind==9||kind==10){
       int slot=10+draw(2);std::vector<int> choose;
       for(int m=0;m<32;m++)if(pc(m)==2&&pc(m&a[8])<=1&&pc(m&a[9])<=1&&m!=a[21-slot])choose.push_back(m);
       a[slot]=choose[draw(choose.size())];
     }else{
       int b=draw(5),c=draw(5);
       for(auto &m:a)if(((m>>b)^(m>>c))&1)m^=(1<<b)|(1<<c);
     }
     int after=errors(s);
     double temp=0.65-0.64*(double(t%10000)/10000);
     if(after<=cost||std::generate_canonical<double,32>(rng)<std::exp((cost-after)/temp))cost=after;
     else a=old;
     if(cost<best){best=cost;write(s,cost,r*100000+t+1);if(!cost)return 0;}
   }
 }
}
