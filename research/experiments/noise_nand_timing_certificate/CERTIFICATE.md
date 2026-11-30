# A certificate for one actually trained 22-parameter NAND executor

**Theorem (precisely scoped):** for the archived two-channel categorical NAND
policy noise seed42 (SHA-256 recorded in certificate.json), consider the
synchronous recurrent dynamics

\[
h_v(t+1)=\tanh(h_v(t)S+(h_a(t)+h_b(t))L+o_v) + e_v(t)
\]

where the neighbor term is zero at leaves, \(o_v=W_{obs}[tag]+b\),
the tags are the supplied leaf 0/1 and NAND gate 2, and each coordinate of
\(e_v(t)\) has absolute value at most \(10^{-5}\). Start all nodes in the
global box \([-1.00002,1.00002]^2\), including the real initialization
\(h=0\). For every finite acyclic NAND graph (with repeated operands,
arbitrary fanout, and arbitrary node numbering allowed), every node of depth
\(d\) enters a correct-representation invariant region by tick \(15+5d\).
All nodes retain correct greedy real-arithmetic logits thereafter.
This is a proof about the **actual archived trained coefficients**, not a
constructed or quantized replacement model, and about the local DAG
execution interface, not raw algorithm synthesis.

## Certificate objects

There are five closed rectangles (lower and upper vectors):

| Region | Lower | Upper | Correct value |
|---|---|---|---:|
| L0 | (0.938, -0.921) | (0.940, -0.919) | 0 |
| L1 | (-0.980, -0.144) | (-0.978, -0.138) | 1 |
| G00 | (-1.00002, -1.00002) | (-0.9999, -0.99) | 1 |
| G01 | (-0.998, -0.995) | (-0.970, -0.825) | 1 |
| G11 | (0.984, 0.967) | (0.998, 0.996) | 0 |

L0, L1 are external input encodings. G00, G01, G11 are classes by the
**values of both predecessors**, not a single centroid per bit. This
distinction is necessary to bound the observed hidden-state variability;
the network itself receives no region label or predecessor value.

The checker asserts each stored coefficient equals its float32
representation exactly and then converts it to the exact dyadic Fraction.
Affine interval propagation is exact rational arithmetic with sign-split
coefficient multiplication. For tanh endpoints, use monotonicity and
\(\tanh z=(\exp(2z)-1)/(\exp(2z)+1)\).
The rational argument is converted to Decimal with directed rounding;
Decimal.exp is specified correctly rounded, and its result is expanded by
one adjacent Decimal on each appropriate side. The resulting ratio is
evaluated exactly as Fraction and rounded outward to denominator
\(10^{16}\). The error allowance is then added on each endpoint.
No empirical readout or floating-only comparison is used as an inequality
proof.

## Verification and induction

The checker verifies the global box remains invariant for either leaf tag
or the NAND tag, even when both children initially range over the global
box. It independently verifies:

- Each leaf rectangle is invariant and is entered from the global box
  by 5 ticks (L0) or 15 ticks (L1).
- For **all 25 ordered predecessor-region pairs**: a target rectangle
  determined by the NAND truth table is invariant under every parent
  state in that rectangle and all child states in the appropriate regions.
  Starting with the entire arbitrary parent global box, iterative enclosure
  enters the target rectangle within at most 3 (G00), 5 (G01), or 4 (G11)
  updates. Each iteration permits child values to change arbitrarily
  **within their fixed certified boxes**; the proof does not assume a
  particular fixed point or child state trajectory. Repeated operands are
  covered because treating the two copies independently only enlarges the
  interval.
- All five rectangle readouts have strictly correct logit-1 minus logit-0
  sign. Minimum absolute real margin = 0.1782021167.

The proof follows by ordinary depth induction. Leaves enter their regions
by tick 15 and stay. If every predecessor of a depth-d gate is already
in its appropriate region at tick 15+5(d-1), the parent (which may still
contain an arbitrary state in the global box) enters its certified region
at most five synchronous updates later. Invariance then guarantees the
readout remains correct indefinitely. Nothing requires topological
evaluation, early stopping, freezing settled gates, or other changes to the
original recurrence. The bound is deliberately conservative: at depth 44
it is 235 ticks, while the registered horizon is 90; this does NOT prove the
registered horizon sufficient. The actual chosen checkpoint was observed
correct by tick45 on the prior prefix-adder audit.

## Numerical implementation scope

The theorem also allows a machine arithmetic corollary, **conditional on
explicit numerical assumptions**, not globally verified platform libm
accuracy. Under IEEE binary32 round-to-nearest scalar multiply/add with
gradual underflow (or a standard fused implementation no less accurate),
the checker derives a worst-case affine-input absolute rounding-error
bound 2.299e-6. The saturation map tanh has real Lipschitz constant
at most 1, so if the actual platform float32 tanh absolute approximation
error is <=7.701e-6 throughout the possible preactivation range, the sum
fits within the theorem's 1e-5 allowance. Dot2 absolute errors are bounded
by 3u times the absolute product sum plus 4 minimum-subnormal steps, with
u=2^-24; neighbor addition, one-hot observation+bias and final additions
also included in exact rational error accounting. Each output logit error
is <1.04e-6 under the same assumptions, leaving a certified logit margin
>0.178200.

The original categorical readout computes probabilities by subtract-max,
exp, sum and divide before argmax. The possible exponent inputs are within
[-20,0]. With a machine logit margin >0.17, runner-up exp input is
<=-0.169 and its true exp <0.85; winner exp has input 0. Allowing exp
absolute error up to 0.001 and normalization error up to 0.001 still leaves
a strict probability margin. These are sufficient numerical assumptions,
not measured properties asserted as proofs. Direct argmax on machine logits
would need no exp assumption. We have **not** exhaustively certified the
actual SIMD/BLAS/libm implementations or all floating-point environments.
No probabilistic sampling guarantee follows; this is greedy decoding.
No certificate is asserted for other learned seeds, widths, arbitrary
operations, or cyclic computation graphs.

Run `python3 certificate.py` from any working directory in the original
checkout, with the historical width2 checkpoint available (see capacity
archive restoration instructions). Machine-readable certificate.json
contains every interval image, entry tick, logit margin and exact source
hash. Search used numerical candidate boxes; validation is independent
rational interval computation.
