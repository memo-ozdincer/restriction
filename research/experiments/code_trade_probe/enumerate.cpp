// Enumerate the isometry that maps an incumbent word x to perm(x) XOR shift.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;

int main(int argc, char** argv) {
    if (argc != 4) return 2;
    int shard = stoi(argv[1]);
    ifstream input(argv[2]);
    vector<int> target(40), trajectory(36);
    for (int &x : target) input >> x;
    for (int &x : trajectory) input >> x;
    if (!input) return 3;
    array<bool,1024> in_target{};
    for (int y : target) in_target[y] = true;
    array<int,10> perm;
    iota(perm.begin(),perm.end(),0);
    long long permutations = 0;
    array<long long,37> overlap_hist{}, forward_hist{}, reverse_hist{};
    array<int,10> winning_perm{};
    int winning_shift = -1, best = -1;
    do {
        if (perm[0] != shard) continue;
        ++permutations;
        array<unsigned short,36> x{};
        for (size_t i=0; i<x.size(); i++) {
            for (int b=0; b<10; b++)
                if ((trajectory[i] >> b) & 1) x[i] |= 1 << perm[b];
        }
        array<unsigned char,1024> overlap{};
        for (auto v : x) for (int y : target) ++overlap[v^y];
        for (int shift=0; shift<1024; ++shift) {
            int count = overlap[shift];
            ++overlap_hist[count];
            if (count>best) {
                best = count;
                winning_perm = perm;
                winning_shift = shift;
            }
        }
        for (bool reverse : {false,true}) {
            auto& h = reverse ? reverse_hist : forward_hist;
            h[0] += 1024-40;
            for (int y : target) {
                int shift = y ^ (reverse ? x.back() : x.front());
                int n = 1;
                while(n<36 && in_target[shift ^ x[reverse ? 35-n : n]]) ++n;
                ++h[n];
            }
        }
    } while (next_permutation(perm.begin(),perm.end()));
    ofstream out(argv[3]);
    out<<permutations<<" "<<winning_shift;
    for (int v : winning_perm) out<<" "<<v;
    out<<"\n";
    for (auto& a : {overlap_hist, forward_hist, reverse_hist}) {
        for(auto n:a) out<<n<<" ";
        out<<"\n";
    }
}
