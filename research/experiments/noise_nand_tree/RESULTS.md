# NAND expression evaluation: paired panel and frozen stretch

Source 16 final policies and exact audits are in
`../noise_generalization_panel/results/noise_nand_tree/results/`.
All arms share an ordinary 1800-update prefix, paired initializations,
task streams, exact binary terminal reward, and matched recurrent node-tick
budgets. The intervention changes only hidden or output perturbations
for the following 1200 updates; training maximum depth3, six ticks.
Four independent initializations, not one selected historical checkpoint.

## Completed paired treatment

Sampled successes (four paired policies on same 128 independently sampled
inputs in each family; 512 policy-word evaluations, not 512 independent inputs).
All evaluation perturbations absent.

| Family / inference ticks | Fixed | Hidden .1 | Hidden .3 | Calibrated logit |
|---|---:|---:|---:|---:|
| Full depth3 / 6 | 512/512 | 512/512 | 512/512 | 512/512 |
| Full depth6 / 14 | 444/512 | 473/512 | 512/512 | 453/512 |
| Full depth8 / 18 | 337/512 | 320/512 | 512/512 | 436/512 |
| Skew depth32 / 66 | 512/512 | 489/512 | 512/512 | 506/512 |

Native training-family competence essentially identical. Depth8 ordinary
exact expected per-seed accuracies [99.99,53.91,56.25,53.12]%; high noise
[99.99,99.99,100.00,99.99]%; logit [100,90.62,95.31,54.69]%.
Thus the effect is repeated across independently initialized seeds; most
ordinary models lose recursive accuracy at greater depths despite retaining
near-perfect native and long skew chain competence. The high-noise advantage
is specifically composition of branching subexpressions, not only generic
long chain propagation. The logit control partially helps depth8, so output
exploration is not categorically irrelevant.

## Frozen shape and depth extrapolation

Registered [before the stretch run](FROZEN_STRETCH_PLAN.md), no new training,
all 16 policies on new independent banks, exact conditional balanced labels.
Each mode comprises four policies; regular banks have 32 independent inputs,
irregular banks have 64 independently generated shapes/inputs. Thus counts
below are evaluations of each policy on a common bank, not independent
training samples. Each irregular shape uses same actual-depth-dependent
inference budget across all modes. Independent recursive expression verifier
and vectorized label generator agree on every case. Verified unroll agrees
bit-for-bit with native forward on small bank. All source/bank hashes and
actual cumulative unroll costs recorded in `frozen_stretch.json`.

| Frozen family at 4D+4 ticks | Fixed | Hidden .1 | Hidden .3 | Logit |
|---|---:|---:|---:|---:|
| Full depth10 (2,047 nodes), 44 ticks | 80/128 | 64/128 | **128/128** | 79/128 |
| Full depth12 (8,191 nodes), 52 ticks | 80/128 | 64/128 | **128/128** | 64/128 |
| Irregular 64 leaves, depth9–15 | 179/256 | 205/256 | **256/256** | 170/256 |
| Irregular 256 leaves, depth13–21 | 171/256 | 190/256 | **256/256** | 169/256 |

Exact expected accuracies at 4D+4 for high noise respectively 99.994%,
99.994%, 99.995% and 99.995%. At shorter preregistered 2D+2 ticks, all
high-noise families remain perfect sampled and greedy except full depth12;
there high-noise expected89.206%, sampled114/128, greedy113/128, with
seed45 56.84% and three other seeds ~100%. Providing 52 rather than 26
iterations recovers seed45. Ordinary remains at same 62.498% both budgets
on regular full depth10/12; a single ordinary seed42 succeeds perfectly on
full depth12, showing the original architecture can discover the computation,
but all ordinary seeds score only ~65–69% on irregular 256-leaf trees.
This distinguishes shape generalization from simply longer recurrence.

NAND is functionally complete but these are arbitrary expressions of a single
operator, not a result about arbitrary algorithm synthesis or all Boolean
circuits. Root label balanced rejection may differ from unconditional leaf
sampling; identical generation in all arms. Fixed number of recurrent ticks
was six during training; much larger inference budget supplied equally.
The result supports learning a reusable nonlinear composition rule in a
second topology (tree instead of arithmetic chain), but finite tests do not
establish unbounded correctness or identify the causal internal mechanism.
