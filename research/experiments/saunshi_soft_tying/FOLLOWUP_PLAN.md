# Local completion decision (after seed42 CE pilot, before further runs)

Parent approved completing the original prespecified 24-endpoint panel on
the same local CPU Torch2.15 platform, at most two workers, after observing
fast (~4–5s/endpoint) seed42 CE. Seed42 native all 99%+, 15-hop/256 exact
frozen28, hard42, free12, soft.1=36, soft10=55; all-step39/3/27/50;
11-hop208/60/127/211; counterfactual pair302/23/142/313. Strong penalty
cosine .99999966, near hard tie, free .9816. These results motivate a
specific causal discriminator: is strong soft tying beneficial beyond
merely repairing untying damage? Does this distinction persist on the
other preregistered qualified checkpoints and under terminal-only RL
rather than CE? Do not interpret more seeds as a significance-only
replication or select whichever arm proves positive. Same full 600 updates
and unchanged original plan for all branches. Complete remaining twenty
local endpoints; no remote submission needed while auth denied.

A separate frozen inference diagnostic will test phase dependence after
training: evaluate 16-key non-wrapping 15-hop cycle bank using usual
periodic blocks, then reorder phase rotation (start at block1,2,3) and
using each block repeatedly as if it alone were a shared processor. The
same task/path and iteration count are preserved, no new learning or
scheduling labels. Hypothesis: free blocks may specialize to incompatible
phase representations and thus cannot freely substitute one another,
whereas soft tie restores interchangeability. This measures reuse of
block transformations and complements primary productive progress.
If rotating/single-block free performance is equally poor as periodic,
native in-place specialization does not by itself prove phase mismatch;
compare train horizon and out-of-horizon all-step/final metrics. Report
all modes and exact trajectory scores. Keep ordinary periodic schedule
primary; this is an analysis-only counterfactual, not inference improvement.
