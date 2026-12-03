# Actual Ouro terminal-credit pilot
**Job 1474691 completed** on one H100, 35s allocated, 14.23s script, peak CUDA memory 11.53GB; pinned public Ouro-1.4B base, revision 574fa66cb8bf5abdc979642d01cf2b79b16bfab1 (not Thinking), frozen author weights and rank4 Q/V adapters, 786432 parameters. Model source/cache manifest checked. Four complete recurrence passes per root, exact one-token digit answer and deterministic independent parser. The joint policy samples exit using the authors' gate hazards plus one answer from the corresponding digit-restricted softmax; stock native default and manually forced fourth matched exactly on diagnostic. **Not independent latent thought trajectories:** the four readout options are prefixes of the same underlying deterministic path. Four single on-policy group-relative terminal-reward updates per branch, 8 roots/8 proposals per update; no intermediate rewards, no test data in training, fixed and joint share actual layer calls.

## Frozen qualification and training
Frozen 96 discovery roots: mean exit masses 1.29e-6, .00289, .30804, .68906; correct digit probabilities .11214, .25864, .32100, .34695. All96 gate modes select exit4. Six rare-correct exit cases (p<.05, conditional q>=.75), 14 roots have high and low conditional correctness across depths; **zero** roots have q4<.3 with earlier q>=.75. This does not qualify a severe AlphaCNOT-like hidden capability, though early readouts have variation. At OOD depth8–12, expected correctness ~.14, near .10 chance; no changed-answer pair correct at any loop.

| Arm | Positive successful draws | Mixed groups | Success draws | Successful positive draw's actual joint/conditional score drops | Whole success Q drops |
|---|---:|---:|---:|---:|---:|
|Fixed4|77|28|77|22|22|
|Joint gate+answer|63|25|71|30|29|

256 proposals each; joint depths [0,1,95,160]. Positive draws may duplicate roots/same actions: fixed 28 and joint 25 unique roots. Rare positive joint draws four, drops two; no robust demonstration of an exposure advantage.

| Heldout endpoint (80 roots) | Expected joint Q | Expected fixed4 q | Restricted greedy4 | Changed-answer pairs both correct at loop4 /22 |
|---|---:|---:|---:|---:|
|Frozen|.38154|.38903|.5875|13|
|Fixed4|.39554|.40359|.5875|13|
|Joint|.39718|.40405|.6250|14|

OOD48 expected joint Q frozen .14108, fixed .14126, joint .14154. No strong comparative capability improvement.

## Exact selected witness
Predeclared witness: joint update0 root0, correct sampled exit3, positive group advantage .37796. Alternate exit4 q falls .69469→.67692, whole Q .69998→.68668. Source score logπ=-1.7858→-1.7952. Pre/post logits and loss replayed exactly with same Adam state.

| Diagnostic | Target alternate q | Total Q |
|---|---:|---:|
|Actual full update|.67692|.68668|
|Selected successful draw only|.70183|.71329|
|Exact expected reward gradient on root only|.69642|.70145|
|Zero current gradient|.69469|.69998|

Source→alternate virtual untied per-occurrence gradient matrix:
```
[[ .49961, .31828, .13964, .17841],
 [-.24064, 1.32753, .73572,-.08705],
 [-.01989,-.23188,1.77171,1.53092],
 [ 0,0,0,0]]
```
Diagonal sum +3.59885, offdiag +2.32352, tied +5.92236. **The selected witness contradicts recurrence-specific destructive reuse as explanation.** Full raw gradient projects positively onto target logq (+1.11678), but actual Adam update suppresses it; this is the very first optimizer step (no preexisting momentum). Ordinary batch and coordinate-wise preconditioning, limited adapter capacity, and BF16 finite steps are plausible explanations. The same-root or selected-only gradient is not evidence of independent latent reasoning routes. See bounded REPLAY_PLAN.md for all total-Q-loss events.

Reproducible artifacts: PLAN.md, run.py, run.sbatch, exact raw output.json, summary.json from independent analyze.py, code and data SHA256, scheduler proof. Original model and actual pre-update adapters/optimizer snapshots retained only in scratch, locations and hashes in scheduler_and_artifact.txt; weights explicitly not in Git. No claims of new method or robust improvement.

## Completed bounded replay, job1478135
One H100, normal compute, 53 seconds allocation /27.76 seconds script, peak19.98GB. Same exact weights and trajectories, **no new training**. Preregistered all 12 unique update/root/successful-depth combinations with actual positive terminal advantage and declining total Q; 7 unique roots (4 in update0, 2 in update1, 1 in update2). Target is the strongest other readout depth, not selected by gradient. All three observed updates reproduce pre/post logits, loss, and adapter weights **exactly (zero maximum absolute error)**.

| Update/root | Q before | Actual Adam Q | Same-L2-norm raw gradient step Q |
|---|---:|---:|---:|
|0/0|.69998|.68668|.70845|
|0/3|.20656|.20624|.20812|
|0/5|.77477|.77297|.79225|
|0/6|.18843|.17332|.19686|
|1/0|.29301|.28891|.30192|
|1/5|.64739|.64585|.65439|
|2/7|.08783|.08600|.09041|

**Recurrence-specific sign reversal: 0/12.** Every diagonal-only source/alternate-readout gradient dot is positive; every tied off-diagonal sum is also positive; every total tied dot positive. Same-root and full raw group objectives, exact expected batch terminal reward gradient, and even the actual Adam parameter displacement have **positive** autograd first-order directional projections toward total Q on all7 roots. Yet the observed finite Adam step decreases Q; the matched-step-norm Euclidean displacement increases Q on all7. The earlier suggestion of coordinate preconditioning flipping a first-order sign is therefore rejected here. The observed finite effect depends on update direction but may be nonlinear curvature and/or BF16 casting/rounding; the autograd derivative of a BF16 implementation is not a rigorous derivative of its quantization map. These are selected on **observed** Q-loss, not representative rates. Do not elevate this to optimizer folklore or a general claim about latent credit. Keep exact negative result, cull tied-depth interference as explanation on this panel. No further compute.

Raw matrices, all projected quantities, matched-norm predictions, exact replay data and scheduler proof: replay.json, replay.py, replay.sbatch, replay.sha256, replay_scheduler_and_artifact.txt. No independent latent trajectory branching tested, only exit choices along the same recurrent trajectory.

### Pending directional step-scale / dtype diagnostic
Parent authorized a final discriminating replay after the above result. Job1478148 accepted under def-zhijing/compute (1 H100,15min) with exact source checksums matched. Registered SCALE_PLAN.md and staged scale.py+scale.sbatch at /scratch/memoozd/rrl/latent-ou-credit-scale-20261203-01. Same seven Q-loss roots, every archived Adam-displacement scale 0,.025,.05,.1,.25,.5,1, native BF16 and same BF16-valued frozen weights cast to FP32 (TF32 disabled), no training. Last authenticated observation: PENDING (Priority). Subsequent SSH multiplex broke and authentication denied; no result available and no blind resubmission. This may continue independently on scheduler. Retrieve and audit only once user restores access; do not claim any outcome.

### Step-scale / dtype diagnostic completed (job1478148)
Retrieved after SSH restoration: COMPLETED exit0,26s H100 allocation/9.58s script, peak5.98GB. BF16 archived 0/1 endpoints reproduce all six exact logits with zero error. Same frozen BF16-valued base weights cast to strict FP32 (TF32 disabled), same adapters and archived parameter displacement, no optimization. For all7 preregistered Q-loss roots, Q increases monotonically at every step scale in FP32, whereas native BF16 has irregular nonmonotone behavior. Full-scale before→after:

| Update/root | BF16 Q | FP32 Q |
|---|---:|---:|
|0/0|.699981→.686678|.680925→.708403|
|0/3|.206562→.206243|.200997→.208825|
|0/5|.774774→.772966|.771297→.799466|
|0/6|.188428→.173324|.178833→.196868|
|1/0|.293015→.288908|.294269→.295966|
|1/5|.647386→.645849|.648572→.670056|
|2/7|.087833→.085996|.085475→.087511|

Example 0/6 all seven scales BF16 [.188428,.185297,.173293,.167849,.159591,.186257,.173324] vs FP32 [.178833,.179274,.179717,.180601,.183269,.187757,.196868]. Strong dtype-specific finite probability rounding/quantization confound. Does not prove BF16 caused learning failure globally (these roots selected by observed BF16 loss), but destroys interpretation of these seven as evidence of intrinsic recurrence-specific or even FP32 finite optimization conflict. Same base tensor values, numerical operation precision differs; no assertion that FP32 reproduction is native model accuracy. Keep precision result, stop. Raw scales.json and job log/hash in scale_scheduler_and_artifact.txt.
