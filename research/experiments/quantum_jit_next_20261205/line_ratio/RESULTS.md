# Line JIT competitive ratio: fixed-stream multipath and swap-locality

## New positive consequences

1. **Exact arbitrary-width optimality criterion:** if any optimum's used physical SWAP edges have connected components of ≤3 vertices, best JIT is exactly optimal.
2. **Arbitrary-width factor-two criterion:** if those components have width≤5, best JIT≤2OPT. This uses independently checked finite **anchored block multipath debt antichains**, not a deterministic adaptive one-route policy.
3. **General locality-dependent theorem:** JIT≤sum_B C_m K_B, with C_m≤3m−5 for any m≥2 (singleton cost0); C_m=1 for m2–3, 2 for m4–5, 3 for m6–7, 5 for m8–9 by certificates. This improves the previous full-width 2(n−2) bound when the optimum uses well-separated small SWAP regions. Exact decomposition and analytic potential proofs in THEOREM.md.

| Block width | Anchored single-route certificate | Fixed-stream multipath improvement |
|---:|---:|---:|
|2|1|—|
|3|1|—|
|4|3|2 (28 profiles)|
|5|3|2 (298 profiles)|
|6|3|not tested anchored multipath|
|7|3|—|
|8|5|—|
|9|5|—|

Anchored certificates are stricter than ordinary path routing: cross-block requests can demand a token at an exact boundary. Endpoint requests are explicitly included; for n8–9 even C3/4 fail adaptive one-route comparison (not an offline counterexample).

Independent dense certificate checker confirms exactly 224 transitions for the 28-profile certificate and 2,980 for the 298-profile one; each transition checked against domination by another certificate profile. Direct generator/certificate separation: antichain.py, antichain4/5.jsonl, verify_antichain.py, verified_antichain.jsonl. The independent checker computes monotone gate destinations by explicit adjacent SWAP recursion, not the generator's meeting-cut formula.

For singleton-route factors, anchored.py, anchored_certificate2..9.txt.gz, verify_anchored.cpp, verified_anchored.jsonl independently check all 409,112 permutations through width9, all rank relabel, internal pair and both endpoint unary inequalities. The verifier uses direct lexicographic ranking.

## Fixed-stream counterexample search

Moving reference whole-profile beam: ref cost K capped, keep sparse exact minimum JIT costs up to2K; each ref swap relabels relative ranks, each gate adjacent in reference. Search evaluates cumulative exact JIT cost, not heuristic objective, for counterexample eligibility. All histories replayable; no positive witness found.

| Width | Ref SWAP cap K | Beam per budget | Max events | Result |
|---:|---:|---:|---:|---|
|6|10|1,000|80|no >2 certificate|
|7|12|1,000|80|no >2 certificate|
|8|12|500|80|no >2 certificate|

This is a heuristic beam, not proof of universal factor2; dropped profiles are not explored. See profile.cpp/profile6/7/8.txt. The beam's priority uses exact fixed-reference adaptive potential (not actual future cost). Prior fixed-stream and adaptive distinction maintained.

## Other observations / controls

- Two-shadow pairwise Kendall potential fails already at width4 (id + [1,3,0,2], gate rank1 and2, required2, maximum decrease0). See two_shadow.cpp/two_shadow.txt. No theorem.
- Exact full profile closure in anchored width4 with reference budget3 or4 and no beam: 14,243 and187,227 reachable profiles, no >2 witness. Budgets5/6 capped at500,000; superseded by unbounded-stream antichain certificate.
- Normalized finite slack/profile closure attempts failed or hit300,000 cap; these are conservative certificate failures, not real counterexamples. Monotone debt vector with domination is materially stronger.
- Unanchored width6 multipath C2 antichain: D=0,S=4 fails conservative certificate; no inference about true ratio. D=2,S=8 Python initial implementation was superseded by faster C++ indexed dominance; bounded result below. No broad constant theorem claimed.

No manuscript edits, no new cluster allocation or training.

C++ antichain unanchored width6, D=2,S=8: failed conservative certificate after 13,530 processed maximal candidates, 44,373 total accepted profiles, 35,570 live at failure. Independent exact replay of its fixed trace proves no >2 counterexample (see failed_replay.jsonl). Wider clipping might close but was not run; the fixed-stream all-width constant-factor problem remains open.
