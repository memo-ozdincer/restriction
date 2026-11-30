# Structural audit of mature failed trajectories

Registered prior to computing structural outcomes. No training or new task
selection. Reconstruct native frozen-bank continuations for all initially
0/32 snapshots from existing AC fixed-bank diagnostics (same batch shape,
row order and seed). Check exact source/action replay and saved hit counts;
record discrepancies if numeric sampling differs. Compare common repeat,
ordinary final, uniform-full final and adaptive-full final. Each retained
successful suffix is independently verified on joined root path.

Hypotheses: (1) some successful revivals preserve a nontrivial part of the
old prefix after chronological loop erasure, rather than return to its
root and solve again; (2) some preserve old prefix while using a newly
favored suffix, as measured by common-versus-later per-action NLL for
both segments; (3) distinguish a mathematically necessary detour from
mere old path loops (report raw vs loop-erased lengths and distance from
root). Use no oracle in policy; distance only post-hoc structural audit.
Can show concrete state paths and action sequences, not claim semantic
novelty or learning causality. Fixed-bank diagnostics are independent
of training archive; same snapshot may overlap among policies/seeds.

Root-overlap followup (registered after observed nonzero preserved edges):
Does successful revival produce complete loop-erased routes outside the
ordinary mature policy's native root sample bank? Generate 128 independent
root-only trajectories for each original source root with ordinary final
and adaptive full final. Compare exact state-route and suffix-edge overlap
of successful revived first paths. Compare probability of preserved old
edges under common vs each later policy. This is an empirical overlap
diagnostic with finite sample budget, not proof a novel route is impossible
under either policy.

CNOT H12 complementary check: first successful archived key after an
observed earlier zero-hit group (same seed/root/depth/state). Saved
representative actual winning suffix and source prefix permit structural
loop-erasure analysis with independent truth table verifier. Compare to
first successful key without earlier zero-hit, across all revival arms.
No historical failed suffix available; no token-level old-policy weights
at capture, so cannot establish forgotten-prefix likelihood here.
