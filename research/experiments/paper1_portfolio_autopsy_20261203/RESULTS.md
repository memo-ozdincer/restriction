# W3: no evidence that compiled-reward training collapses exact draft diversity

Registered archive autopsy on 100 held-out GL8 roots ×50 fixed frames ×3 policies. Independently replayed every raw candidate and every valid compiled/canonical candidate. Canonical form is exact within adjacent commuting-CNOT swap equivalence, not a general compiler basin identity; no new generation or training.

| Frozen policy / training | Valid drafts / 5000 | Mean raw commutation classes /root | Mean compiled commutation classes /root | Median compiled classes | Compiled pair collision | Mean compiled single draft (invalid=100) | Best 8 | Best 50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Frozen | 4856 | 48.50 | 48.00 | 48 | .000655 | 22.867 | 18.31 | 17.59 |
| Raw reward | 4855 | 48.52 | 48.03 | 48 | .000677 | 22.884 | 18.41 | 17.59 |
| Compiled reward | 4829 | 48.27 | 47.85 | 48 | .000514 | 23.305 | 18.38 | 17.62 |

The apparent reduction in mean distinct compiled classes is smaller than the reduction in valid candidates; the compiled arm has *lower* collision probability. No support for the proposed structural diversity-collapse explanation. All three are nearly maximal under this exact equivalence notion, which might be too fine to detect functional basin overlap. Mean single-draft performance also deteriorates, rather than improving at expense of portfolio. Thus do not use this as evidence that per-draft reward collapses useful diversity or add a hand-engineered diversity reward by default.

**Decision:** cull this mechanism claim at its tested scale. A separate best-of-K objective remains an interesting test only if it demonstrably changes reachable terminal quality rather than simply adding diversity. Preregister strong matched expected-cost arm and exact compiler-optimized classical alternatives, compare paired K curves and actual wall. Source digests and all per-root scores are in results.json.
