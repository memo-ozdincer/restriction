#define main band_main
#include "search.cpp"
#undef main
#include <functional>
int main(int argc, char **argv) {
  if (argc != 4)
    return 2;
  std::ifstream in(argv[1]);
  int k = std::stoi(argv[2]), cap = std::stoi(argv[3]);
  M floor = 0, start = 0, goal = 0;
  int pl = -1, y = 0;
  std::string l;
  while (std::getline(in, l)) {
    if (l.size() != 8 || y >= 16)
      return 3;
    for (int x = 0; x < 8; x++) {
      char c = l[x];
      int z = 8 * y + x;
      if (c == '#')
        continue;
      floor |= bit(z);
      if (c == '*' || c == '$')
        start |= bit(z);
      if (c == '*' || c == '.' || c == '+')
        goal |= bit(z);
      if (c == '@' || c == '+')
        pl = z;
    }
    y++;
  }
  M frozen = start;
  for (;;) {
    M possible = 0, free = floor & ~frozen;
    for (int d : dx)
      possible |= shift(free, d) & shift(free, -d);
    M n = frozen & ~possible;
    if (n == frozen)
      break;
    frozen = n;
  }
  std::cout << "frozen";
  for (M t = frozen; t; t -= low(t))
    std::cout << " " << idx(low(t));
  std::cout << "\n";
  if (frozen & ~goal) {
    std::cout << "dead fixed\n";
    return 0;
  }
  start ^= frozen;
  floor ^= frozen;
  goal ^= frozen;
  auto choose = [&](M data, auto visit) {
    std::function<void(M, int, M)> loop = [&](M rest, int left, M sel) {
      if (!left) {
        visit(sel);
        return;
      }
      while (rest) {
        M b = low(rest);
        rest -= b;
        loop(rest, left - 1, sel | b);
      }
    };
    loop(data, k, 0);
  };
  std::unordered_map<State, int, Hash> queries;
  choose(start, [&](M b) {
    queries.emplace(State{b, idx(low(flood(bit(pl), floor & ~b)))}, 0);
  });
  int num = int(queries.size());
  std::unordered_map<State, int, Hash> seen;
  std::vector<State> q;
  auto add = [&](State s) {
    if (seen.emplace(s, 1).second) {
      q.push_back(s);
      queries.erase(s);
    }
  };
  choose(goal, [&](M b) {
    M free = floor & ~b;
    while (free) {
      M r = flood(low(free), floor & ~b);
      add({b, idx(low(r))});
      free &= ~r;
    }
  });
  size_t i = 0;
  for (; i < q.size() && q.size() < size_t(cap) && !queries.empty(); i++) {
    auto [b, p] = q[i];
    M r = flood(bit(p), floor & ~b);
    for (int d : dx) {
      M movable = b & shift(r, d) & shift(floor & ~b, 2 * d);
      while (movable) {
        M z = low(movable);
        movable -= z;
        M nb = b ^ z ^ shift(z, -d);
        add({nb, idx(low(flood(shift(z, -2 * d), floor & ~nb)))});
      }
    }
  }
  std::cout << "k " << k << " checked " << num << " remaining "
            << queries.size() << " visited " << q.size() << " expanded " << i
            << " exhausted " << (i == q.size()) << "\n";
  if (i == q.size())
    for (auto [s, _] : queries) {
      std::cout << "missing " << s.player;
      for (M t = s.boxes; t; t -= low(t))
        std::cout << " " << idx(low(t));
      std::cout << "\n";
    }
  return 0;
}
