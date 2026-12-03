#include <algorithm>
#include <array>
#include <fstream>
#include <numeric>
#include <vector>
using namespace std;

int main(int argc, char** argv) {
    if (argc!=4) return 2;
    int shard=stoi(argv[1]);
    ifstream in(argv[2]);
    array<int,40> optimum;
    array<int,36> path;
    for(int& w:optimum) in>>w;
    for(int& w:path) in>>w;
    if(!in) return 3;
    array<int,10> perm;
    iota(perm.begin(),perm.end(),0);
    array<long long,2048> counts{};
    array<int,1024> possible{};
    do {
        if(perm[0]!=shard) continue;
        array<int,40> moved{};
        for(int t=0;t<40;t++) {
            for(int b=0;b<10;b++)
                if((optimum[t]>>b)&1) moved[t] |= 1<<perm[b];
        }
        array<unsigned short,1024> masks{};
        for(int i=0;i<11;i++) {
            for(int y:moved) masks[path[i]^y] |= 1<<i;
        }
        for(int shift=0;shift<1024;shift++) {
            int mask=masks[shift];
            ++counts[mask];
            if((mask&1023)==1023) {
                for(int y:moved) ++possible[y^shift];
            }
        }
    } while(next_permutation(perm.begin(),perm.end()));
    ofstream out(argv[3]);
    for(auto v:counts) out<<v<<" ";
    out<<"\n";
    for(auto v:possible) out<<v<<" ";
    out<<"\n";
}
