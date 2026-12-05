# Strong broom witness and extremal leading coefficient

The previous selected width8/9 exact family runs identified broom2 budgets15/21 with worst placements of a common pattern. This motivates the sharper theorem below. It proves the budget needed for a particular witness exactly, for all stem lengths. It does not assert the broom's entire worst-case budget equals that witness.

Let B_m consist of path vertices 0,...,m−1 and two extra leaves at vertex0 (m≥3), n=m+2. Its target automorphism group swaps the two extra leaves, fixes stem. Write the leaf labels L_1=m and L_2=m+1. Consider initial stem layout

[ m−3, m−4, ..., 1, L_1, L_2, 0 ]

(the descending positive prefix is empty at m=3), and leaf labels m−2,m−1 in either order. Requested gate is (0,L_1). We prove its exact orbit distance and minimum anticipation are

$$d(x,A)=m(m+1)/2-1,\qquad J(x,(0,L_1))=m(m-1)/2=\binom m2.$$

## Weighted-list quotient

Represent layout as a list [two leaf slots, stem0,...,stem(m−1)]. Leaves may be reordered in the representation at zero cost, since physical leaf identities are symmetric and target orbit accepts either final order of L_1,L_2. A physical root-leaf swap is represented by reordering leaves if necessary then swapping slots1,2; physical stem swaps are usual adjacent list swaps. Thus any physical route gives a weighted adjacent-swap sequence with cost1 at every edge except edge(0,1) of the list, cost0. Conversely any such list sequence can be simulated with exactly its paid cost in the physical broom by tracking which real leaf is in each abstract slot. Cost-free list swaps are representation reorderings, not physical movements. Target list is [L_1,L_2,0,1,...,m−1] with arbitrary initial pair order of the leaf labels.

Projection deleting any token from every intermediate list turns a swap between two retained tokens into an adjacent transposition at either the same or a smaller index; its cost never increases (free swaps remain free, paid may become free). Swaps involving deleted tokens disappear.

## Exact distance, equality consequences

Choose any list route to target. Delete positive stem labels in decreasing order m−1,m−2,...,1, one at a time. At stage k, retained labels are L_1,L_2,0,1,...,k and initial list has k among first two slots (because original order of positives is decreasing except free order of initial leaf pair). Its final slot is k+2. It must traverse all unit-cost edges from slot1 through slot k+2, so its own paid swaps at this stage cost at least k+1. Deleting it leaves a valid smaller weighted-list route, whose retained operations cannot cost more than their corresponding pre-deletion operations. The remaining trio has minimum cost0 since its initial and target order both L_1,L_2,0. Hence full cost ≥ sum_{k=1}^{m−1}(k+1)=m(m+1)/2−1.

The bound is attained by repeatedly bubbling the largest remaining positive label rightward to its final slot (free-reorder to bucket slot1 if necessary), leaving that suffix fixed. Every stage costs exactly k+1. Thus the formula for orbit distance is exact.

For ANY optimum the preceding additive lower bound must be equality at every deletion stage. Three important consequences:

1. No paid event swapping two retained tokens may become free at deletion; otherwise at that stage cost would strictly exceed own-paid-largest plus projected cost, making the full lower bound strict.
2. In the projection deleting all labels greater than k, every paid swap involving the largest remaining k moves k one slot to the right (its initial and final positions require net k+1 paid rightward moves; equality gives no paid leftward moves). Free swaps only exchange slots0,1. In particular once k has at least two smaller labels before it in the full list, or equivalently lies at index≥2 in this projection, its projected position can never decrease thereafter.
3. No paid swaps can occur between two members of the distinguished trio L_1,L_2,0: all would remain paid in the trio projection by item1, whose route must have cost0. A paid swap of any positive k with a trio member must move k right, because after deleting larger labels it remains paid by item1 and item2 applies. Consequently the trio member moves left. The same holds for a paid swap of positive k with another smaller positive.

These properties concern every optimum, not only the explicit bubble-largest solver.

## First adjacency forces target orbit

Represent the initial two leaf slots in descending positive-label order, inserting a cost-free representation swap if necessary before following any optimal physical route. Then each positive label k initially precedes every smaller positive and all three distinguished labels. The trio starts in relative order L_1,L_2,0.

First observe that 0 never enters leaf bucket during an optimum: before its first entry no free swap can involve it; since no paid trio crossings, both L_1,L_2 must still precede it, so they would occupy both bucket slots if 0 entered from root. Such entry would swap two trio labels with positive cost, forbidden. Thus 0 always lies after both L labels. Moreover once a leaf label enters bucket, it cannot leave: swapping it out with a positive would move that positive left in a paid swap with a smaller label, forbidden; swapping with another trio member is forbidden as well.

Gate(0,L_1) cannot become adjacent while L_1 lies on the stem: it would then never have entered bucket, so still precedes L_2 in the list (their only possible relative-order exchange is free in the bucket). L_2 lies between L_1 and 0. The only remaining way for adjacency is 0 at root and L_1 in a leaf. Since L_2 precedes 0, L_2 is then the other leaf. At first adjacency the trio therefore occupy precisely the first three list slots.

Now prove all positive labels must be sorted by that time. Fix any k>0. At first gate adjacency it is after all three trio labels, whereas initially it was before every smaller label. Thus there has been a first crossing of k with a smaller label (positive lower than k or any trio member). Project out all labels larger than k. Immediately before this first crossing, k is at projected slot0, and immediately after at slot1, so the crossing is free in the projected weighted list. Item1 above implies that the original crossing was free too: k and the smaller label occupy the two actual leaf slots at that time. Every larger label ell>k lies outside bucket, to the right of both k and that smaller label. In the projection deleting labels larger than ell, ell now has at least two smaller labels before it, and its position can never decrease by item2. Therefore ell can never return to the physical leaf bucket (then it would have projected position≤1); reversing its order with k would require a paid swap moving ell left in its projection, also forbidden. Thus k permanently precedes each ell>k from this first crossing onward. Applying to each k shows all positives ascending by first adjacency.

Together with the trio occupying their target region, this says **the entire target orbit must already be reached at the first gate adjacency** on every optimal geodesic. All d paid swaps precede or include the first resolving move.

## Count anticipation

Label 0 moves left along stem on any optimum, since any swap with positive moves that positive right and no paid trio swaps allowed. It moves exactly m−1 times from far endpoint to root; all m−1 swaps strictly decrease distance to L_1 (which always lies earlier in stem or in a leaf). L_1 moves monotonically left on stem until it enters a leaf (again only paid swaps with positives, moving those right); each of its physical swaps strictly *increases* its distance to 0, which always lies further along stem. All other paid swaps leave both operands stationary. No effective physical swap between operands occurs. Exactly m−1 swaps decrease pair distance. Hence minimum nondecreasing count is d−(m−1)=binom(m,2).

By the forcing-target theorem, append d+1 complete ordered edge lists to initial requested gate to obtain an actual stream requiring this budget. Therefore

$$ A(B_m)\ge \binom{m}{2}=\binom{n-2}{2}. $$

For the extremal maximum over all connected graphs on n vertices, choose any spanning tree and fix target tokens one leaf at a time, removing each fixed leaf before routing the next. At m' remaining vertices, placing the chosen leaf's desired token costs at most m'−1 swaps. Inductively yields total ≤binom(n,2) for reaching any exact target permutation (a standard simple upper bound); reaching the target orbit cannot cost more. A violated gate's prefix has at least one decreasing move, so A(G)≤binom(n,2)−1. Thus

$$ \binom{n-2}{2}\le \max_{|V(G)|=n}A(G)\le\binom n2-1, $$

and the extremal asymptotic leading coefficient is **1/2**, i.e. max A(G)=n²/2−O(n). This is strictly stronger than the line coefficient1/4. Exact extremal additive term remains open.

Scope: m≥3, connected undirected unit swaps, fixed start and gate order, free final layout. This theorem is an analytic consequence of the previously derived anticipation orbit criterion and exact quotient sorting bounds.
