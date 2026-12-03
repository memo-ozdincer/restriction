#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <queue>
#include <random>
#include <vector>
using namespace std;
using GateList = vector<int>;
#ifndef LOCAL_WIDTH
#define LOCAL_WIDTH 4
#endif
constexpr int W=LOCAL_WIDTH;
constexpr int count_words=1<<(W*W);
constexpr int identity=[](){int x=0;for(int i=0;i<W;++i)x|=1<<((W+1)*i);return x;}();
static int8_t parent_gate[count_words], distances[count_words];
int left_apply(int m, int c, int t) { return m ^ (((m >> (W*c)) & ((1<<W)-1)) << (W*t)); }
void build_table() {
    fill(distances,distances+count_words,-1);
    queue<int> work; work.push(identity); distances[identity]=0;
    while(!work.empty()) {
        int m=work.front(); work.pop();
        for(int c=0;c<W;++c) for(int t=0;t<W;++t) if(c!=t) {
            int next=left_apply(m,c,t);
            if(distances[next]>=0) continue;
            parent_gate[next]=8*c+t; distances[next]=distances[m]+1; work.push(next);
        }
    }
    if(count_if(distances,distances+count_words,[](int v){return v>=0;})!=(W==4?20160:9999360)) abort();
}
int mask(int gate) {return (1<<(gate/8)) | (1<<(gate%8));}
bool commute(int a,int b) {return a/8!=b%8 && b/8!=a%8;}
struct Edit {vector<int> picked; GateList replacement; int gain=0;};
struct Stats {long probes=0; int passes=0; vector<Edit> edits;};
Edit sweep(const GateList &seq,int n,bool retime,Stats& stat,long limit) {
    Edit best;
    for(int first=0;first<(int)seq.size();++first) {
        int firstmask=mask(seq[first]);
        // Flexible windows fix their available wires. The contiguous control discovers wires lazily.
        for(int subset=0;subset<(retime?(1<<n):1);++subset) {
            if(retime && (__builtin_popcount((unsigned)subset)!=W || (subset&firstmask)!=firstmask)) continue;
            array<int,8> local{}; array<int,W> global{}; int width=0,used=0,cblock=0,tblock=0,m=identity;
            vector<int> idx;
            for(int k=first;k<(int)seq.size();++k) {
                int a=seq[k], c=a/8,t=a%8, gmask=mask(a);
                if(retime && ((gmask&subset)!=gmask || ((1<<c)&tblock) || ((1<<t)&cblock))) {
                    cblock |= 1<<c; tblock |= 1<<t; continue;
                }
                if(!retime && __builtin_popcount((unsigned)(used|gmask))>W) break;
                for(int v:{c,t}) if(!(used&(1<<v))) {local[v]=width;global[width++]=v;used|=1<<v;}
                m=left_apply(m,local[c],local[t]); idx.push_back(k);
                if(idx.size()<2) continue;
                if(stat.probes>=limit) return best;
                ++stat.probes;
                int gain=(int)idx.size()-distances[m];
                if(gain<=best.gain) continue;
                GateList rev;
                auto wires=global;
                int spare=width;
                for(int v=0;spare<W && v<n;++v)
                    if(!(used&(1<<v)) && (!retime || (subset&(1<<v)))) wires[spare++]=v;
                for(int s=m;s!=identity;) {
                    int a4=parent_gate[s];rev.push_back(8*wires[a4/8]+wires[a4%8]);
                    s=left_apply(s,a4/8,a4%8);
                }
                reverse(rev.begin(),rev.end()); best={idx,rev,gain};
            }
        }
    }
    return best;
}
void apply_edit(GateList &s,const Edit& e) {
    GateList after; size_t j=0;
    for(int k=0;k<(int)s.size();++k) {
        if(k==e.picked.front()) after.insert(after.end(),e.replacement.begin(),e.replacement.end());
        if(j<e.picked.size() && k==e.picked[j]) ++j; else after.push_back(s[k]);
    }
    s=after;
}
GateList optimize(GateList seq,int n,bool retime,Stats& stat,long limit) {
    while(stat.probes<limit) {
        ++stat.passes; Edit e=sweep(seq,n,retime,stat,limit);
        if(!e.gain) break;
        stat.edits.push_back(e); apply_edit(seq,e);
    }
    return seq;
}
GateList shuffle_order(const GateList& s,mt19937& rng) {
    vector<int> ready; vector<int> deg(s.size()); vector<vector<int>> adj(s.size());
    for(int i=0;i<(int)s.size();++i) for(int j=i+1;j<(int)s.size();++j)
        if(!commute(s[i],s[j])) {adj[i].push_back(j); ++deg[j];}
    for(int i=0;i<(int)s.size();++i) if(!deg[i]) ready.push_back(i);
    GateList seq;
    while(!ready.empty()) {
        int p=uniform_int_distribution<int>(0,ready.size()-1)(rng),i=ready[p];
        ready[p]=ready.back();ready.pop_back(); seq.push_back(s[i]);
        for(int j:adj[i]) if(--deg[j]==0) ready.push_back(j);
    }
    return seq;
}
void print_seq(const GateList& v){cout<<'[';for(size_t j=0;j<v.size();++j){if(j)cout<<',';cout<<v[j];}cout<<']';}
int main(int argc,char** argv){
    bool server=argc==2 && string(argv[1])=="--retime-server";
    build_table();
    if(server)cout<<"READY"<<endl; int n,len,seed;
    while(cin>>n>>seed>>len) {
        GateList seq(len);for(int& a:seq)cin>>a;
        long limit=100000000; mt19937 rng(seed);
        for(int arm=0;arm<(server?1:3);++arm) {
            Stats st; const auto t0=chrono::steady_clock::now();
            GateList out=seq;
            if(arm<=1){out=optimize(seq,n,arm==0,st,limit);if(arm==0)limit=st.probes;}
            else {
                out=optimize(seq,n,false,st,limit);
                while(st.probes<limit){
                    auto old=st.probes;auto trial=optimize(shuffle_order(out,rng),n,false,st,limit);
                    if(trial.size()<out.size())out=trial;
                    if(old==st.probes)break;
                }
            }
            auto us=chrono::duration_cast<chrono::microseconds>(chrono::steady_clock::now()-t0).count();
            cout<<"{\"arm\":"<<arm<<",\"probes\":"<<st.probes<<",\"passes\":"<<st.passes<<",\"us\":"<<us<<",\"seq\":";
            print_seq(out);cout<<",\"edits\":[";
            for(size_t j=0;j<st.edits.size();++j){if(j)cout<<',';cout<<"[";print_seq(st.edits[j].picked);cout<<',';print_seq(st.edits[j].replacement);cout<<"]";}
            cout<<"]}\n"; if(server)cout.flush();
        }
    }
}
