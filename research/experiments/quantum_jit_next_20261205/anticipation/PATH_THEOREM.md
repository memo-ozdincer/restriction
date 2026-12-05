# Exact anticipation budget on every line

Use the repository's definition: A(G) is the least k such that every ordered interaction stream has an optimal route with at most k non-distance-decreasing swaps before each gate, counted relative to its current operand distance.

**Theorem.** For n≥2,
$$
 A(P_n)=\max\{0,\lceil n(n-1)/4\rceil-n+1\}=n^2/4-O(n).
$$

**Proof.** Relabel logical tokens so the target orbit is identity and the reversed line. By the established anticipation orbit criterion, maximize over layouts x and target consecutive-label gate (a,a+1) the minimum number of non-decreasing swaps on an orbit geodesic before the gate first becomes adjacent.

Let T=n(n−1)/2, I the inversion count of x for ascending order. Adjacent swaps to identity have minimum count I (each decreases one inversion); those to reverse have count T−I. Thus any shortest orbit path chooses ascending when I<T/2, descending when I>T/2, either when equal.

Suppose first ascending is chosen. Denote the tokens strictly between the two operands in the initial layout as the interior (length s). Every interior token is either low (<a) or high (>a+1), because labels are consecutive. Define K as the number of high-before-low ordered pairs within that interval. Along a shortest route to ascending order:

- Every swap removes an inversion. A low initially between operands can leave that interval only to the left: leaving to the right would invert its correct relative order with the rightmost operand. Symmetrically a high can leave only to the right. This holds regardless of the operands' mutual order.
- If initially a high precedes a low inside the interval, the two tokens must exchange relative order before the operands become adjacent. In fact they must exchange before either can leave; the high must exit right, the low left. Their exchange is a swap of two nonoperand tokens and is non-distance-decreasing.
- Therefore at least K such swaps are required. Conversely, stable-sorting the interior into lows followed by highs takes exactly K adjacent high/low inversion swaps. Then move lows left across the left operand and highs right across the right operand, each an inversion-removing and gate-distance-decreasing swap. These moves lead to adjacency and each lies on an ascending geodesic, because they all reduce the inversion count by one. Thus the exact minimum anticipation before adjacency on ascending geodesics is K.

Write s=L+H for the numbers of low and high interior tokens (possibly both zero). Applying the same argument to descending order reverses the class roles: its exact anticipation is LH−K. The minimizing orientation rule above gives
$$
 J(x,a)=\begin{cases}
 K & I<T/2,\\
 LH-K & I>T/2,\\
 \min(K,LH-K) & I=T/2.
 \end{cases}
$$
For I<T/2, let B=ceil(T/2)−1 be the maximal integer allowed I. Each interior token contributes at least one distinct inversion with an operand, and the K high-low pairs are additional distinct inversions. Hence I≥K+s and
$$
 K\le\min(\lfloor s^2/4\rfloor,B-s).
$$
If s=n−2 this is at most B−n+2 = ceil(T/2)−n+1. If s≤n−3 it is at most floor((n−3)^2/4), no larger than B−n+2 for n≥5 (real difference (n−5)/4≥0; n=4 direct). Descending uniquely optimal is symmetric. On an orientation tie, J≤floor((n−2)^2/8), again at most B−n+2 for n≥6; n=2..5 direct. The budget is zero when n≤4 by this bound (or the universal line theorem).

For tightness at n≥5, set s=n−2, choose a,a+1 balanced in label order so L=floor(s/2), H=ceil(s/2). Place a at the left endpoint, a+1 at the right endpoint, all other tokens inside; sort within low and high classes individually. A binary word with L lows, H highs realizes any integer inversion count in [0,LH], e.g. via adjacent swaps taking all-low-before-high to all-high-before-low. Choose K=B−s=ceil(T/2)−n+1, which lies in [0,LH] for n≥5. Then I=K+s=B<T/2 exactly, so ascending is unique nearest orientation; preceding calculation gives J=K. The general forcing-orbit stream consisting of gate(a,a+1) and B+1 copies of all consecutive logical pairs realizes this necessary per-gate budget, with unrestricted optimum B. This constructs a family of actual ordered streams, not merely a distance obstruction. QED.

**Interpretation:** Although earlier competitive-price result gives a linear *ratio* bound for line routing, the number of anticipatory swaps required by an exactly optimal route can be quadratic in hardware width. This is an absolute per-gate minimum; it does not mean JIT-only route cost ratio is quadratic.

**Example:** n=10, A=14; n=20, A=76; n=100, A=2376. The minimum unrestricted cost of the explicit forcing witness is B, approximately n²/4, with most of those swaps relating two nonoperand tokens before the first interaction.
