#include <array>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <string>
int main() {
    std::ifstream file("seed.txt");
    std::array<uint32_t,40> code{};
    std::string row;
    int i=0;
    while (file >> row) {
        if (row.size()!=28 || i==40) return 1;
        for (int j=0;j<28;++j) if(row[j]=='1') code[i] |= 1u<<j;
        ++i;
    }
    if(i!=40) return 1;
    // Increasing sequence of all 28-bit integers with seven set bits.
    for(uint32_t w=127; w<(1u<<28);) {
        uint64_t blocks=0;
        for (int j=0;j<40;++j)
            if(__builtin_popcount(w & code[j])>2) blocks |= uint64_t(1)<<j;
        std::cout.write(reinterpret_cast<const char*>(&w),sizeof(w));
        std::cout.write(reinterpret_cast<const char*>(&blocks),sizeof(blocks));
        uint32_t low=w & -w, next=w+low;
        w=next | ((next ^ w)/low >> 2);
    }
}
