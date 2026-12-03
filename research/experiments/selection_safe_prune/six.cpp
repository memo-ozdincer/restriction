#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
using Map=uint64_t;
using Seq=vector<int>;
constexpr Map identity=1ULL+(1ULL<<7)+(1ULL<<14)+(1ULL<<21)+(1ULL<<28)+(1ULL<<35);
Map apply(Map m,int c,int t){ return m^(((m>>(6*c))&63ULL)<<(6*t));}
struct Entry{uint8_t gate,depth;};
using Ball=unordered_map<Map,Entry>;
struct Stats{uint64_t calls=0,lookups=0,excluded=0,nodes=0,lmc=0;};
Ball build(){
 Ball ball;vector<Map> layer={identity};ball.emplace(identity,Entry{0,0});ball.reserve(300000);
 for(int d=1;d<=4;++d){
   vector<Map> next;
   for(Map m:layer)for(int c=0;c<6;++c)for(int t=0;t<6;++t)if(c!=t){
     Map q=apply(m,c,t);if(ball.emplace(q,Entry{uint8_t(8*c+t),uint8_t(d)}).second)next.push_back(q);
   }
   layer=move(next);
 }
 return ball;
}
bool solve(Map m,int cap,const Ball& ball,Stats& st,Seq& path){
 st.calls++;st.lookups++;
 auto it=ball.find(m);
 auto finish=[&](Map v,Seq suffix){
   // From identity to v via the stored BFS parents, then undo the query-side moves.
   path.clear();
   while(v!=identity){const int g=ball.at(v).gate;path.push_back(g);v=apply(v,g/8,g%8);}
   reverse(path.begin(),path.end());
   path.insert(path.end(),suffix.rbegin(),suffix.rend());
 };
 if(it!=ball.end()){if(it->second.depth>cap)return false;finish(m,{});return true;}
 if(cap<=4)return false;
 for(int c=0;c<6;c++)for(int t=0;t<6;t++)if(c!=t){
   Map v=apply(m,c,t);st.lookups++;
   if(ball.find(v)!=ball.end()){finish(v,{8*c+t});return true;}
 }
 if(cap==5)return false;
 for(int c=0;c<6;c++)for(int t=0;t<6;t++)if(c!=t){
   Map v=apply(m,c,t);
   for(int a=0;a<6;a++)for(int b=0;b<6;b++)if(a!=b && (a!=c || b!=t)){
     Map w=apply(v,a,b);st.lookups++;
     if(ball.find(w)!=ball.end()){finish(w,{8*c+t,8*a+b});return true;}
   }
 }
 return false;
}
#include "bound.hpp"
#include "lmc.hpp"
std::unordered_map<Map,int> lmc_cache;
bool prune_budget(Map m,int budget,int mode,Stats& st){
 if(mode<4)return bound<6>(m,mode==3)>budget;
 auto mt=transpose_map<6>(m);
 if(std::max(directional_bound<6>(m,false),directional_bound<6>(mt,false))>budget)return true;
 if(mode==4 || mode==6 || mode==8){
   if(std::max(directional_bound<6>(m,true),directional_bound<6>(mt,true))>budget)return true;
   if(mode==4)return false;
 }
 if(mode>=7){auto it=lmc_cache.find(m);if(it!=lmc_cache.end())return it->second>budget;}
 ++st.lmc;
 int v=lmc_bound<6>(m,mt);
 if(mode>=7)lmc_cache.emplace(m,v);
 return v>budget;
}
bool descend(Map m,int budget,int prev,int mode,const Ball& ball,Stats& st,Seq& witness) {
 ++st.nodes;
 if (prune_budget(m,budget,mode,st)){st.excluded++;return false;}
 if (budget<=4){
   st.lookups++;
   auto it=ball.find(m);
   if(it==ball.end() || it->second.depth>budget)return false;
   witness.clear();
   while(m!=identity){int g=ball.at(m).gate;witness.push_back(g);m=apply(m,g/8,g%8);}
   reverse(witness.begin(),witness.end());return true;
 }
 for(int c=0;c<6;c++)for(int t=0;t<6;t++)if(c!=t){
   int g=8*c+t;
   if(g==prev || (g<prev && c!=prev%8 && t!=prev/8))continue;
   if(descend(apply(m,c,t),budget-1,g,mode,ball,st,witness)){witness.push_back(g);return true;}
 }
 return false;
}
bool deep_solve(Map m,int cap,int mode,const Ball& ball,Stats& st,Seq& witness){
 ++st.calls;
 for(int d=std::min(cap,4);d<=cap;d++)
   if(descend(m,d,-1,mode,ball,st,witness))return true;
 return false;
}
struct Edit{Seq picked,insert;int gain=0;};
Edit sweep(const Seq& seq,int mode,const Ball& ball,Stats& st){
 Edit best;Seq witness;
 for(int first=0;first<(int)seq.size();first++)for(int s=0;s<256;++s){
   int g0=seq[first],firstmask=(1<<(g0/8))|(1<<(g0%8));
   if(__builtin_popcount((unsigned)s)!=6 || (s&firstmask)!=firstmask)continue;
   array<int,8> local{};array<int,6> global{};array<int,12> selection{};
   int used=0,width=0,bc=0,bt=0,length=0,ct=0,tt=0,dc=0,dt=0;Map m=identity;
   for(int k=first;k<(int)seq.size() && length<12;k++){
     int g=seq[k],c=g/8,t=g%8,cb=1<<c,tb=1<<t;
     if((s&(cb|tb))!=(cb|tb) || (cb&bt) || (tb&bc)){bc|=cb;bt|=tb;continue;}
     if(!(used&cb)){local[c]=width;global[width++]=c;used|=cb;}
     if(!(used&tb)){local[t]=width;global[width++]=t;used|=tb;}
     dc|=ct&cb;dt|=tt&tb;ct|=cb;tt|=tb;
     selection[length++]=k;m=apply(m,local[c],local[t]);
     if(width!=6)continue;
     int cap=min(mode>=2?8:6,length-best.gain-1);if(cap<0)continue;
     if(mode==1){
       int rows=0,cols=0;
       for(int r=0;r<6;r++){int dif=((m^identity)>>(6*r))&63U;rows+=dif!=0;cols|=dif;}
       int lb=max(rows,__builtin_popcount(unsigned(cols)));
       if(lb>cap){st.excluded++;continue;}
     }
     if(mode>=2){if(!deep_solve(m,cap,mode,ball,st,witness))continue;}
     else if(!solve(m,cap,ball,st,witness))continue;
     Seq projected;for(int w:witness)projected.push_back(8*global[w/8]+global[w%8]);
     best={Seq(selection.begin(),selection.begin()+length),move(projected),length-int(witness.size())};
   }
 }
 return best;
}
int main(){
 using Clock=chrono::steady_clock;auto start=Clock::now();auto ball=build();
 cout<<"READY "<<ball.size()<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
 int mode,n;
 while(cin>>mode>>n){
   lmc_cache.clear();Seq seq(n);for(auto&g:seq)cin>>g;Stats st;auto t=Clock::now();int edits=0;
   while(true){
     Edit e=sweep(seq,mode,ball,st);if(!e.gain)break;
     Seq next;size_t j=0;
     for(int k=0;k<(int)seq.size();k++){
       if(k==e.picked[0])next.insert(next.end(),e.insert.begin(),e.insert.end());
       if(j<e.picked.size() && k==e.picked[j])++j;else next.push_back(seq[k]);
     }
     seq=move(next);edits++;
   }
   cout<<edits<<" "<<st.calls<<" "<<st.lookups<<" "<<st.excluded<<" "<<chrono::duration<double>(Clock::now()-t).count();
   if(mode>=4)cout<<" "<<st.nodes<<" "<<st.lmc;
   for(int g:seq)cout<<" "<<g;cout<<endl;
 }
}
