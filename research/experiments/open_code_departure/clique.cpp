#include <algorithm>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
vector<vector<char>> edge;
vector<vector<unsigned>> orbit;
vector<int> path; int best=0,goal=35;
long long nodes=0,cap;
bool expand(const vector<int>& candidates,int score){
 ++nodes;
 if(score>best){ best=score;cout<<nodes<<" "<<score;for(int i:path)for(auto x:orbit[i])cout<<" "<<x;cout<<"\n"<<flush;}
 if(score>=goal||nodes>=cap)return true;
 vector<vector<int>> colors;vector<int> maxWeight;
 for(int i:candidates){
   int c=0;while(c<int(colors.size())&&any_of(colors[c].begin(),colors[c].end(),[&](int j){return edge[i][j];}))++c;
   if(c==int(colors.size())){colors.emplace_back();maxWeight.push_back(0);}
   colors[c].push_back(i); maxWeight[c]=max(maxWeight[c],int(orbit[i].size()));
 }
 vector<int> ordered,bound;int lim=0;
 for(int c=0;c<int(colors.size());c++){lim+=maxWeight[c];for(int i:colors[c]){ordered.push_back(i);bound.push_back(lim);}}
 for(int p=int(ordered.size())-1;p>=0;p--){
   if(score+bound[p]<=best)return false;
   int v=ordered[p];vector<int> next;
   for(int q=0;q<p;q++)if(edge[v][ordered[q]])next.push_back(ordered[q]);
   path.push_back(v);
   if(expand(next,score+orbit[v].size()))return true;
   path.pop_back();
 }
 return false;
}
int main(int argc,char**argv){
 cap=stoll(argv[1]);if(argc>2)goal=stoi(argv[2]);int n;cin>>n;orbit.resize(n);edge.assign(n,vector<char>(n));vector<int> candidates(n);
 for(auto &g:orbit){int k;cin>>k;g.resize(k);for(auto &x:g)cin>>x;}
 for(int i=0;i<n;i++){int k;cin>>k;while(k--){int j;cin>>j;edge[i][j]=edge[j][i]=1;}}
 iota(candidates.begin(),candidates.end(),0);vector<int> degree(n);
 for(int i:candidates)degree[i]=accumulate(edge[i].begin(),edge[i].end(),0);
 stable_sort(candidates.begin(),candidates.end(),[&](int a,int b){return degree[a]>degree[b];});
 bool stopped=expand(candidates,0);
 cerr<<"nodes "<<nodes<<" best "<<best<<" stopped "<<stopped<<"\n";
}
