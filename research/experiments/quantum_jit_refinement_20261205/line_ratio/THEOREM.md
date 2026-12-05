# Linear competitive bound via nonmonotone triples

Consider arbitrary finite fixed-order two-token requests on an n-vertex line, unit adjacent SWAPs, arbitrary common initial layout and free final layout. JIT requires every SWAP before the next requested interaction to strictly decrease the operand distance. Best JIT knows the entire stream.

**Theorem.** For n≥3,

    JIT ≤ 2(n−2) OPT.

The factor is at most linear in hardware width, independent of stream length and arbitrary overlapping/repeated gates. This improves the earlier quadratic weighted-Kendall result. Widths≤2 have zero routing cost trivially.

**Proof.** Fix an optimal unrestricted reference route. Let q denote the reference layout and p the layout of our JIT route. Give each token its rank in q. For an unordered set of three tokens, inspect their ranks when listed in physical order in p. Call the triple nonmonotone if that sequence is neither increasing nor decreasing. Define the nonnegative potential

    Φ(p,q) = 2 × number of nonmonotone triples.

Initially p=q, so Φ=0.

Advance the reference to its layout immediately before the next requested interaction. Under each adjacent reference SWAP, the two tokens' ranks are consecutive; only their relative rank comparison changes. Every triple not containing both tokens has exactly the same pattern as before. Only n−2 triples contain both tokens, so Φ can increase by at most 2(n−2) per reference SWAP.

Now the requested tokens have consecutive ranks in q. If already adjacent in p, execute immediately. Otherwise let L,R be their left and right physical tokens in p (their target rank orientation may be either direction), with exactly g>0 intermediate tokens. Consider the two extreme JIT outcomes p_L (move L all the way right until adjacent to R) and p_R (move R all the way left until adjacent to L). Both cost exactly g and use only strictly distance-reducing SWAPs. Neither exchanges L with R. We claim the exact identity

    [Φ(p,q)−Φ(p_L,q)] + [Φ(p,q)−Φ(p_R,q)] = 2g.

Partition triples into three groups:
- **Neither operand:** physical relative order is untouched in both routes, so each contributes zero.
- **Exactly one operand:** group two corresponding triples {L,x,y} and {R,x,y}. Since L,R have consecutive target ranks, their relative rank comparisons to x,y coincide when substituted for one another. Moving L all the way right makes its physical position relative to x,y the same as R's; the latter's order relative to x,y is unchanged. Thus their new contribution in p_L is twice the original R-triple contribution. Symmetrically their new contribution in p_R is twice the original L-triple contribution. The combined potential changes cancel exactly.
- **Both operands and third token x:** if x is exterior to the original interval between L,R, its relative order with both operands is unchanged, contributing zero. If x is interior, its rank is either below both operands or above both (their ranks are consecutive). Its initial physical order is L,x,R, necessarily nonmonotone. The two extreme meetings give x,L,R or L,R,x. Exactly one of these is monotone (increasing or decreasing, depending on the operands' original orientation). Thus this triple contributes two to the summed potential decrease, once per interior x.

The claim follows. At least one extreme meeting therefore decreases Φ by at least g, paying all its SWAPs. Choose it and execute the gate in both layouts, which changes no token positions. Repeat for all requested interactions. The total JIT SWAP count is at most the sum of these potential decreases. Since Φ begins at zero and stays nonnegative, this sum is bounded by the potential increases from reference SWAPs, at most 2(n−2) OPT. QED.

This is an existence bound using the optimum reference, not an algorithm for finding OPT efficiently. The exact disjoint-gate subproblem has stronger tight uniform factor two (previous work). Whether an absolute constant upper bound holds for arbitrary fixed-order streams remains unresolved.

## Finite stronger certificate: factor three through nine vertices

Represent our layout by its permutation p of token ranks in the reference q. A reference adjacent SWAP corresponds to relabeling consecutive ranks in p (not physically swapping our adjacent positions). Let f≥0 on permutations, f(identity)=0, satisfying:

1. For every such rank relabeling p→r, f(r)≤f(p)+C.
2. For each consecutive-rank pair currently separated by g>0 intermediate tokens, there is a valid JIT meeting layout p' with f(p')+g≤f(p).

The same telescoping argument above immediately gives JIT≤C OPT for *all* fixed streams at that width. We solved the finite maximization/minimization game by integer value iteration, starting f=0, repeatedly taking the maximum of zero, all f(r)−C, and all g+min_meets f(p'). A finite unchanged iterate with f(identity)=0 is a certificate. Saved exact potentials for width3–5 with C=2 and width6–9 with C=3. No claim that these are sharp offline constants.

A positive value at identity for C=2 in width6–9 refutes this stronger adaptive comparison game: it lets reference/adversary choose future swaps and gates after observing the JIT meeting choices. It is not a counterexample for a single fixed offline gate stream.
