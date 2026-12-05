// Replay: c++ -O3 -std=c++17 xor_frontier.cpp -o /tmp/xor-frontier
// Input lines: input width, extra budget, node cap, then distinct target masks.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <iostream>
#include <sstream>
#include <unordered_set>
#include <vector>

using Mask = std::bitset<1024>;
using Gate = std::array<int, 3>;

struct Solver {
    Mask target;
    std::unordered_set<uint64_t> visited;
    size_t limit;
    std::vector<Gate> witness;
    bool capped = false;
    bool filter = false;

    bool visit(std::vector<int> signals, Mask have, std::vector<int> aux,
               std::vector<Gate> path, int left) {
        uint64_t key = 0;
        for (int x : aux) key = (key << 10) | x;
        if (!visited.insert(key).second) return false;
        if (visited.size() > limit) { capped = true; return false; }
        Mask queued;
        std::vector<Gate> choices;
        for (size_t i = 0; i < signals.size(); ++i) {
            for (size_t j = 0; j < i; ++j) {
                int a = signals[i], b = signals[j], z = a ^ b;
                if (have[z] || queued[z]) continue;
                if (target[z]) {
                    have.set(z);
                    signals.push_back(z);
                    path.push_back({a,b,z});
                } else if (left) {
                    queued.set(z);
                    choices.push_back({a,b,z});
                }
            }
        }
        if ((target & ~have).none()) { witness = path; return true; }
        Mask allowed;
        allowed.set();
        if (filter && left == 1) {
            // Grant every other target for free. A target with no pair in this
            // enlarged library must pair the last auxiliary with a library value.
            auto library = signals;
            for (int t=1;t<1024;++t) if (target[t] && !have[t]) library.push_back(t);
            Mask present = have | target;
            for (int t : library) {
                if (have[t]) continue;
                Mask must;
                bool decomposable = false;
                for (int v : library) {
                    if (present[t ^ v]) { decomposable = true; break; }
                    must.set(t ^ v);
                }
                if (!decomposable) allowed &= must;
            }
        }
        for (auto gate : choices) {
            int z = gate[2];
            if (!allowed[z]) continue;
            // The last auxiliary must unlock a first missing target immediately.
            if (left == 1 && std::none_of(signals.begin(), signals.end(), [&](int v) {
                return target[z ^ v] && !have[z ^ v];
            })) continue;
            auto next = aux;
            next.insert(std::lower_bound(next.begin(),next.end(),z),z);
            signals.push_back(z);
            path.push_back(gate);
            auto new_have = have;
            new_have.set(z);
            if (visit(signals,new_have,next,path,left-1)) return true;
            signals.pop_back();
            path.pop_back();
            if (capped) return false;
        }
        return false;
    }
};

int main(int argc,char**) {
    std::string line;
    while (std::getline(std::cin,line)) {
        std::istringstream in(line);
        int n, extra, t;
        Solver solver;
        solver.filter = argc > 1;
        if (!(in >> n >> extra >> solver.limit) || n<1 || n>10 || extra<0 || extra>6) return 2;
        std::vector<int> inputs;
        Mask have;
        for (int i=0; i<n; ++i) { inputs.push_back(1<<i); have.set(1<<i); }
        while (in >> t) {
            if (t<=0 || t>=(1<<n)) return 2;
            solver.target.set(t);
        }
        bool ok = solver.visit(inputs,have,{}, {},extra);
        std::cout << (ok ? "SAT" : solver.capped ? "UNKNOWN" : "UNSAT") << " " << solver.visited.size();
        for (auto g : solver.witness) std::cout << " " << g[0] << "," << g[1] << "," << g[2];
        std::cout << std::endl;
    }
}
