# Real game-tree transfer
Motivating result: alternating depth-10 min/max accuracy was 99.98% after
noise vs 57.72% ordinary at matched ticks, while train trees were depth <=3.
Test frozen evaluators on exact game trees from legal late tic-tac-toe and
4x4 gravity connect-three positions. The input is the enumerated tree with
terminal payoff and min/max nodes, not board positions; this tests computation
over meaningful game-derived tree structure, not game playing or discovering
the tree. Each variable-arity move choice is encoded as a balanced binary
min/max reduction; unary choices are collapsed. Balance positions by exact
optimal value, independently check root via a memoized board solver. No training.
