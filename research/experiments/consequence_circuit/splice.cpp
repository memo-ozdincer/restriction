#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <queue>
#include <unordered_map>
#include <utility>
#include <vector>
using Word=uint64_t;
using namespace std;
constexpr Word id8=0x8040201008040201ULL;
Word step(Word m,int gate) {
    Word control=(m>>(8*(gate/8)))&255;
    return m^(control<<(8*(gate%8)));
}
struct Edge{int next,gate,source;};
struct Prefix{Word used,map;};
struct Graph{
    unordered_map<Word,int> index;vector<vector<Edge>> adj;
    int vertex(Word m){
        auto [it,fresh]=index.emplace(m,(int)adj.size());
        if(fresh)adj.emplace_back();
        return it->second;
    }
    void insert(Word a,Word b,int gate,int source){
        int i=vertex(a),j=vertex(b);
        for(auto &e:adj[i]) if(e.next==j) return;
        adj[i].push_back({j,gate,source});
    }
};
void encode(const vector<int> &seq,int source,int cap, Graph &g,Word& target,long& ideal_count,int& exhausted){
    Word s=id8;
    for(int a:seq){Word v=step(s,a);g.insert(s,v,a,source);s=v;}
    if(target && target!=s)abort(); target=s;
    if(cap==0)return;
    if(seq.size()>63)abort();
    vector<Word> deps(seq.size());
    for(size_t j=0;j<seq.size();++j)
        for(size_t i=0;i<j;++i) if(seq[i]/8==seq[j]%8 || seq[i]%8==seq[j]/8) deps[j]|=Word(1)<<i;
    vector<Prefix> q{{0,id8}};
    unordered_map<Word,Word> known{{0,id8}};
    bool limited=false;
    for(size_t k=0;k<q.size();++k) {
        auto [used,m]=q[k];
        for(size_t i=0;i<seq.size();++i){
            Word bit=Word(1)<<i;
            if((used&bit) || (deps[i]&~used))continue;
            Word v=step(m,seq[i]),u=used|bit;
            auto it=known.find(u);
            if(it==known.end()){
                if(q.size()==size_t(cap)){limited=true;continue;}
                known.emplace(u,v);q.push_back({u,v});
            } else if(it->second!=v)abort();
            g.insert(m,v,seq[i],source);
        }
    }
    ideal_count+=q.size();exhausted+=!limited;
}
int main(){
    int K,cap;
    while(cin>>K>>cap){
        auto t0=chrono::steady_clock::now();Word target=0;Graph g;long ideals=0;int exhausted=0;
        for(int i=0;i<K;++i){
            int n;cin>>n;vector<int> seq(n);for(int &a:seq)cin>>a;
            if(n)encode(seq,i,cap,g,target,ideals,exhausted);
        }
        int start=g.index.at(id8),dest=g.index.at(target);vector<int> last(g.adj.size(),-1),action(last),source(last);
        queue<int> q;q.push(start);last[start]=start;int expanded=0;
        while(!q.empty() && last[dest]<0){
            int s=q.front();q.pop();++expanded;
            for(auto e:g.adj[s]) if(last[e.next]<0) {
                last[e.next]=s;action[e.next]=e.gate;source[e.next]=e.source;q.push(e.next);
            }
        }
        vector<pair<int,int>> route;
        for(int s=dest;s!=start;s=last[s])route.emplace_back(action[s],source[s]);
        reverse(route.begin(),route.end());
        long edges=0;for(auto &a:g.adj)edges+=a.size();
        auto us=chrono::duration_cast<chrono::microseconds>(chrono::steady_clock::now()-t0).count();
        cout<<"{\"vertices\":"<<g.adj.size()<<",\"edges\":"<<edges<<",\"ideals\":"<<ideals<<",\"complete\":"<<exhausted<<",\"expanded\":"<<expanded<<",\"us\":"<<us<<",\"route\":[";
        for(size_t i=0;i<route.size();++i){auto [a,j]=route[i];if(i)cout<<',';cout<<'['<<a<<','<<j<<']';}
        cout<<"]}\n";
    }
}
