# Finite-step diagnostic registered after job1478135
All seven Q-loss roots had positive autograd projection along the actual
Adam displacement yet finite Q decline. Hypothesis: directional finite
nonlinearity vs BF16 numerical casting, not a first-order tied-depth
conflict. Audit all seven roots without changing archived batch size,
weights, tasks, or replay settings. Evaluate exactly archived parameter
path θ(s)=θ_before+s(θ_after−θ_before), s in [0,.025,.05,.1,.25,.5,1],
for each of the three relevant update batches. BF16 native base and
same frozen BF16-valued base parameters cast to FP32; adapters FP32 master
in both, their per-invocation forward cast changes with activation dtype.
Set TF32 off for FP32. Distinct dtype numerical probe, not native accuracy
comparison. Anchor BF16 0 and 1 against archived pre/post logits. Save all
q and Q, gate PDF, depth logits and full-vocab sanity. No gradients, no
optimization, no new training, one H100/15min normal compute. Distinguish
whether FP32 retains negative long-step result, has positive small-step
slope and then reversal, or numerically differs already at s=0. Do not
attribute exclusively to BF16 if both endpoint losses persist; do not
select any step scale to improve performance. Report all roots.
