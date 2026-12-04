# Native transient induction for mixed operand languages — exact partial advance

**Decision:** unrestricted mixed-operand addition is NOT yet certified. The prior homogeneous theorem is substantially extended to exponentially many mixed operands at arbitrary width, on both archived streams, without retraining. The relevant abstraction is a finite automaton over predecessor *time traces*, not only simultaneous neighboring rectangles.

## Exact results

1. **Bounded-propagation mixed language (strongest):** both archived 16D models, both source carries, every finite word over all four operand pair tags with at most two consecutive carry-propagating tags (01 or 10). At every tick >=48 every sum and carry is correct, with independent coordinate disturbances <=1e-5 at every step. Three-symbol suffixes (including exact incoming carry) give 133 reachable trace modes and 492 edges for each panel.
2. **Free block language:** for both archived 16D noisy adder models (streams 1 and 2), both source carries, and arbitrary finite prefixes of arbitrary concatenations of
   - A = (00,11)
   - B = (00,10,11,01)
   where each tag specifies the two input bits at a position, all sum and carry readouts are correct **at every tick ≥48** for every width. No width-dependent settling time is needed for this restricted language. Every coordinate at every step may additionally be disturbed independently by at most 1e-5. This is not a periodic language: at W=4n there are at least 2^n distinct inputs from independent AA-vs-B choices. All four tags occur. Minimal certificate: three block-end modes (source, A, B) and six edges. Both block types end carry 1; the first tag resets carry to 0. Certificate covers cuts inside either block because each intermediate bit has its own certified trace and terminal readout.
3. **Free reset language:** every word over {00,11}, both carries and models, correct forever at tick48, same disturbance allowance. Five reachable suffix modes and ten edges on both models.
4. **Periodic mixed language:** exact proofs in 9/12 panels. Patterns (00,11) and (00,10,11,01) both carries/models; alternating (01,10) only stream1 carry0. Entry max(50,W+24) for length-2 and max(52,W+24) for length-4 patterns. This provides a separate proof with slanted temporal phase and residue.

All positive results are for the exact dyadic learned weights, exact-real tanh, additive bounded coordinate noise; do not silently identify this statement with unrestricted mixed words or IEEE hardware without a separate roundoff budget derivation.

## Proof structure

Each trace mode contains boxes indexed by time t=0..48 for the state of an already preceding bit. For each edge, propagate from the exact zero native initialization through the entire edge-specific sequence of operands, retaining correlated **mode identity across time**. Each last intermediate trace is included in the corresponding successor mode. Exact transition containment at each t plus the complete set of grammar edges proves native reachability by induction along position and time. Terminal boxes contain the tick48 trace and satisfy the correct stationary one-step inclusions for each edge; all required linear readout margins are strictly positive. The exact checker in blocks.py reconstructs the graph and operands rather than trusting the proposal, directly checks all conditions, and uses the existing rational/directed-tanh implementation in synthesize.py. Candidate search uses float geometry only, with 1e-10 extra proposal slack; exact checker uses unchanged 1e-5 hypothesis. No model fitting.

This mode-conditioned trace proof is stricter than testing many trajectories; width never appears in the finite checker. It demonstrates a useful forbidden-attractor distinction for mixed inputs but does not establish all mixed input correctness.

## Discriminating negative controls

- Single suffix-tube closure on unconstrained mixed propagate tags failed for both streams and K=2..5; fixed concrete traces in stream2 remained narrow. Merging histories is the problem at the tested abstraction resolution.
- Disjunctive whole-trace search on arbitrary propagate tags hit 4,096-mode cap in both inflation settings; not a counterexample to the network's correctness.
- Arbitrary mixed words with bounded runs of propagates M=1..3: native finite-tick trace closure succeeds, but coarse stationary tail boxes lose readout margin. Retaining recent reset history tests this explicit hypothesis (suffix_reset.py).
- Failed numerical synthesis or checker rejection is not a mathematical counterexample. Preserve the first candidate failures as compressed evidence. No additional width-only runs.

## Reproduction

Run scripts in this directory using Python3 and NumPy; source checkpoint paths and hashes are resolved by trace.load() against the prior adder context archives. Exact re-verification of serialized candidates: python3 replay.py. Files ending .json.gz contain ordinary JSON compressed for repository transport. Initial candidate controls are kept separately. PLAN.md and the per-test plans capture motivations, cap/choices, and stop criteria. The certifier is unchanged upstream. No GPU or remote cluster used.

The free block theorem subsumes the periodic four-tag pattern and demonstrates arbitrary combinations of mixed operand motifs, a material advance beyond homogeneous inputs. The remaining obstacle is unconstrained mixing of long propagate intervals and tails; a successful grammar extension would broaden the proven language, not imply unrestricted words.

### Broadest suffix result

Retaining the last three exact (operand tag, incoming carry) pairs gives an exact certificate for both streams and both source carries on every word having no more than two consecutive propagate tags (01 or 10). Both reset tags 00/11 and both propagation tags can be chosen freely within this sole regular-language restriction. 133 modes and 492 edges; uniform 48-tick settling, disturbance 1e-5. This generalizes free block and reset languages; proof bounds do not depend on width. This is the first demonstrated broad arbitrary-mixed language rather than a fixed pattern. All four exact proofs passed; worst certified correct logit margin (across all bits and both readouts) exceeds 8.98. The finite-graph closure is exact under the stated disturbance model. The larger-history variant repairs the coarse reset-tail failure without changing weights.

### Artifact inventory

The tracked minimal reproducible package consists of all top-level *.py, *.md, *.log, source.sha256, candidate_inventory.json, periodic-* JSON[.gz], trace-* JSON, disj-* JSON, reset-proof/reset-screen JSON[.gz], suffix-proof/suffix-screen JSON[.gz], blocks-?-1-? JSON[.gz], and SHA256SUMS. The redundant K=2..4 block candidates plus initial_blocks/ and reset_initial/ remain local compressed files (48 files, 32,739,164 bytes in the current inventory); candidate_inventory.json records SHA-256, paths, sizes, and compact outcome summaries. Those files are not needed to independently verify the strongest claim. A source-tail singleton corruption is rejected. All 21 positive primary certificates replayed successfully from serialized endpoints, including all four full M=2 panels; corrupted source-tail control rejected. Logs: replay2.log plus replay-suffix-1-1.log, replay-suffix-2-0.log, replay-suffix-2-1.log.
