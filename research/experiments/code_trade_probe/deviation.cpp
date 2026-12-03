// Does any ordering of a supplied optimum survive a bounded number of deviations?
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <set>
#include <unordered_map>
#include <vector>
using namespace std;
using mask_t=unsigned long long;
array<bitset<1024>,1024> compat;
array<int,40> target;
array<int,1024> position;
vector<array<int,40>> group;
unordered_map<mask_t,int> seen;
vector<int> best, route;
int limit, only_step;

void make_group() {
    array<int,10> p;
    for(int b=0;b<10;b++) p[b]=b;
    do {
        array<int,40> moved{};
        for(int i=0;i<40;i++) for(int b=0;b<10;b++)
            if((target[i]>>b)&1) moved[i] |= 1<<p[b];
        for(int y:target) {
            int offset=y^moved[0];
            array<int,40> action{};
            bool valid=true;
            for(int i=0;i<40;i++) {
                int j=position[moved[i]^offset];
                if(j<0) {valid=false;break;}
                action[i]=j;
            }
            if(valid) group.push_back(action);
        }
    } while(next_permutation(p.begin(),p.end()));
}

void visit(mask_t picked,int deviations,bitset<1024> legal) {
    // Every previously visited class is explicitly expanded by orbit here.
    auto it=seen.find(picked);
    if(it!=seen.end() && it->second<=deviations) return;
    for(const auto& a:group) {
        mask_t m=0;
        for(mask_t tmp=picked;tmp;tmp&=tmp-1) m|=1ULL<<a[__builtin_ctzll(tmp)];
        auto entry=seen.emplace(m,deviations);
        if(!entry.second) entry.first->second=min(entry.first->second,deviations);
    }
    if(route.size()>best.size()) best=route;
    if(best.size()==40) return;
    array<int,1024> degree{};
    int top=0;
    for(int x=0;x<1024;x++) if(legal[x]) {
        degree[x]=(compat[x]&legal).count();
        top=max(top,degree[x]);
    }
    for(int i=0;i<40;i++) if(!(picked & (1ULL<<i))) {
        int x=target[i];
        int next=deviations+(degree[x]<top);
        if(next>limit || (next>deviations && only_step && int(route.size()+1)!=only_step)) continue;
        route.push_back(x);
        visit(picked|(1ULL<<i),next,legal&compat[x]);
        route.pop_back();
        if(best.size()==40) return;
    }
}
int main(int argc,char** argv) {
    if(argc!=2 && argc!=3) return 2;
    only_step=argc==3?stoi(argv[2]):0;
    limit=stoi(argv[1]);
    position.fill(-1);
    for(int i=0;i<40;i++){cin>>target[i];position[target[i]]=i;}
    if(!cin) return 3;
    for(int i=0;i<1024;i++) for(int j=0;j<1024;j++)
        if(__builtin_popcount(i^j)>=4) compat[i].set(j);
    make_group();
    visit(0,0,bitset<1024>{}.set());
    cout<<"{\"budget\":"<<limit<<",\"step\":"<<only_step<<",\"group_size\":"<<group.size()<<",\"visited_sets\":"<<seen.size()<<",\"words\":[";
    for(size_t i=0;i<best.size();i++) cout<<(i?",":"")<<best[i];
    cout<<"]}\n";
}
