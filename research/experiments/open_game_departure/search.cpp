#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using M = __uint128_t;
const int dx[] = {-8, 1, 8, -1};
M bit(int x) { return M(1) << x; }
M low(M x) { return x & (-x); }
int idx(M x) {
  return uint64_t(x) ? __builtin_ctzll(uint64_t(x))
                     : 64 + __builtin_ctzll(uint64_t(x >> 64));
}
M shift(M x, int d) { return d > 0 ? x << d : x >> (-d); }
M expand(M x) { return (x >> 8) | (x << 8) | (x << 1) | (x >> 1); }
M flood(M p, M floor) {
  for (;;) {
    M v = p | (expand(p) & floor);
    if (v == p)
      return v;
    p = v;
  }
}
struct State {
  M boxes;
  int player;
  bool operator==(const State &o) const {
    return boxes == o.boxes && player == o.player;
  }
};
struct Hash {
  size_t operator()(const State &s) const {
    uint64_t a = uint64_t(s.boxes), b = uint64_t(s.boxes >> 64);
    a = (a ^ (b * 0x9e3779b97f4a7c15ULL) ^
         uint64_t(s.player) * 0xbf58476d1ce4e5b9ULL);
    a = (a ^ (a >> 30)) * 0xbf58476d1ce4e5b9ULL;
    return a ^ (a >> 27);
  }
};
struct Node {
  State state;
  int parent, pos, dir;
};
struct Side {
  std::vector<Node> nodes;
  std::unordered_map<State, int, Hash> index;
  size_t head = 0;
  int add(State st, int parent, int pos, int dir) {
    auto [it, ok] = index.emplace(st, int(nodes.size()));
    if (ok)
      nodes.push_back({st, parent, pos, dir});
    return ok ? it->second : -1;
  }
};
M static_valid(M target, M floor, bool reverse) {
  for (;;) {
    M next = target;
    for (int d : dx)
      next |= reverse ? (shift(target, d) & shift(floor, 2 * d) & floor)
                      : (shift(target, -d) & shift(floor, d) & floor);
    if (next == target)
      return next;
    target = next;
  }
}
int main(int argc, char **argv) {
  if (argc != 5)
    return 2;
  std::ifstream in(argv[1]);
  int limit = std::stoi(argv[2]), cap = std::stoi(argv[3]);
  std::string mode = argv[4];
  M floor = 0, start = 0, goal = 0, fixed = 0;
  int player = -1, y = 0;
  std::string line;
  while (getline(in, line)) {
    if (line.size() != 8 || y >= 16)
      return 3;
    for (int x = 0; x < 8; x++) {
      int z = 8 * y + x;
      char c = line[x];
      if (c == '#')
        continue;
      floor |= bit(z);
      if (c == '*' || c == '$')
        start |= bit(z);
      if (c == '*' || c == '.' || c == '+')
        goal |= bit(z);
      if (c == '@' || c == '+')
        player = z;
      if (c == '*' && y > limit)
        fixed |= bit(z);
    }
    y++;
  }
  start ^= fixed;
  goal ^= fixed;
  floor ^= fixed;
  M valid[] = {static_valid(goal, floor, false),
               static_valid(start, floor, true)};
  Side side[2];
  State root{start, idx(low(flood(bit(player), floor & ~start)))};
  side[0].add(root, -1, -1, -1);
  M free = floor & ~goal;
  while (free) {
    M r = flood(low(free), floor & ~goal);
    side[1].add({goal, idx(low(r))}, -1, -1, -1);
    free &= ~r;
  }
  int meet[] = {-1, -1};
  std::string status = "cap";
  while (true) {
    bool avail[2];
    for (int s = 0; s < 2; s++)
      avail[s] = side[s].head < side[s].nodes.size() &&
                 side[s].nodes.size() < size_t(cap);
    if (mode == "forward")
      avail[1] = false;
    if (!avail[0] && !avail[1])
      break;
    int s = !avail[0]   ? 1
            : !avail[1] ? 0
            : side[0].nodes.size() - side[0].head <=
                    side[1].nodes.size() - side[1].head
                ? 0
                : 1;
    auto &here = side[s], &other = side[1 - s];
    int id = here.head++;
    auto st = here.nodes[id].state;
    M r = flood(bit(st.player), floor & ~st.boxes);
    for (int j = 0; j < 4; j++) {
      int d = dx[j];
      M candidates;
      if (s)
        candidates = st.boxes & shift(r, d) & shift(floor & ~st.boxes, 2 * d) &
                     shift(valid[s], d);
      else
        candidates = st.boxes & shift(r, d) & shift(floor & ~st.boxes, -d) &
                     shift(valid[s], -d);
      while (candidates) {
        M z = low(candidates);
        candidates -= z;
        M dest = shift(z, s ? -d : d);
        M boxes = st.boxes ^ z ^ dest;
        M pl = s ? shift(z, -2 * d) : z;
        State out{boxes, idx(low(flood(pl, floor & ~boxes)))};
        int child = here.add(out, id, s ? idx(dest) : idx(z), j);
        if (child < 0)
          continue;
        auto hit = other.index.find(out);
        if (hit != other.index.end()) {
          meet[s] = child;
          meet[1 - s] = hit->second;
          status = "solved";
          goto done;
        }
      }
    }
    if (here.head == here.nodes.size()) {
      status = s ? "reverse_exhausted" : "forward_exhausted";
      break;
    }
  }
done:
  std::cout << status << " " << side[0].nodes.size() << " "
            << side[1].nodes.size() << " " << side[0].head << " "
            << side[1].head << "\n";
  if (meet[0] >= 0) {
    for (int s = 0; s < 2; s++) {
      std::vector<std::pair<int, int>> p;
      for (int k = meet[s]; side[s].nodes[k].parent >= 0;
           k = side[s].nodes[k].parent)
        p.emplace_back(side[s].nodes[k].pos, side[s].nodes[k].dir);
      if (!s)
        std::reverse(p.begin(), p.end());
      for (auto [z, j] : p)
        std::cout << z << " " << j << "\n";
    }
  }
  return 0;
}
