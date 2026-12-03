#include <array>
#include <cstdint>
#include <iostream>
#include <random>
#include <vector>

using Mask = std::array<uint64_t, 16>;
using Graph = std::array<Mask, 1024>;

void construct(const Graph& compatible, int seed, int timing) {
    Mask active;
    active.fill(~uint64_t(0));
    std::mt19937 rng(seed);
    std::vector<int> code;
    int scores = 0;
    while (true) {
        int best = -1;
        std::vector<int> ties;
        for (int block=0; block<16; ++block) {
            auto scan = active[block];
            while (scan) {
                int word = 64*block + __builtin_ctzll(scan);
                scan &= scan-1;
                int degree = 0;
                if (int(code.size())+1 != timing) {
                    ++scores;
                    for (int j=0; j<16; ++j)
                        degree += __builtin_popcountll(active[j]&compatible[word][j]);
                }
                if (degree > best) { best = degree; ties.clear(); }
                if (degree == best) ties.push_back(word);
            }
        }
        if (ties.empty()) break;
        int word = ties[std::uniform_int_distribution<int>(0,int(ties.size())-1)(rng)];
        code.push_back(word);
        for (int j=0; j<16; ++j) active[j] &= compatible[word][j];
    }
    std::cout << seed << " " << timing << " " << scores;
    for (int word : code) std::cout << " " << word;
    std::cout << "\n";
}

int main() {
    Graph compatible{};
    for (int i=0; i<1024; ++i)
        for (int j=0; j<1024; ++j)
            if (__builtin_popcount(i^j)>=4)
                compatible[i][j/64] |= uint64_t(1)<<(j%64);
    std::mt19937 timing(20261203);
    for (int i=0; i<4096; ++i) {
        int step=std::uniform_int_distribution<int>(1,40)(timing);
        construct(compatible,700000+i,0);
        construct(compatible,700000+i,step);
    }
}
