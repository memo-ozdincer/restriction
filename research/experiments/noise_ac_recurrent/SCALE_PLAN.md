# Frozen difficulty, inference and local-robustness audit

Registered after observing prefix competence (2/4 qualify) and before reading
continuation outcomes. Does noise yield a more reliable reusable search policy
rather than merely speeding hitting probabilities? On original cap11 graph,
evaluate every final policy and frozen prefix at decision ticks 1,3,6,12,
terminal horizons32/64/128. Report exact absorbing terminal hitting for native
moderate, matched heldout, every nonrepresentative barrier, and difficulty
strata. Evaluate a randomized hidden-state initialization at the first decision
only, thereafter original zero-init stationary policy: 128 uniform [-1,1]
states per root, compute expected success by64 from exact continuation value.
No canonical oracle greedy action labels, and no perturbation applied at
training. Compare perturbation minus zero-init value at 3/6/12 decision ticks.
This is stochastic policy robustness, not NAND truth-table invariance.

Cap extrapolation: build native elementary transition graph restricted to
total length12 AND each relator length<=10, preserving existing encoder
dimensions. At cap11 the extra maximum-relator restriction is redundant.
Take all length11 states newly connected to trivial goals at cap12 but
outside cap11 component. Deterministically group by the existing canonical
symmetries; choose up to 16 representatives across distinct groups, matched
to length11 states inside cap11 with same distance and legal action count
where possible. This is an extension graph with extra legal moves, not
the original environment; report candidate count and independent witness
replay (use exact word operations) for every chosen start. Evaluate original
stationary policies at ticks3/6, horizons64/128; no fine-tuning. Also evaluate
the original heldout cap11 roots embedded in cap12 graph to separate
novel roots from additional legal choices. Full exact DP if graph size
<=2.5M states; otherwise abort cap12 audit rather than invent a heuristic
or silently change task. All scoring is offline, newly sampled roots never
entered training. No claim about unresolved AC or external SOTA.
