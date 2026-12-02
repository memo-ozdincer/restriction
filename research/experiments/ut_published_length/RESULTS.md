# Published-code Looped Transformer parity: negative downscaled pilot

## Result and interpretation

All four runs complete, **0/2 ordinary and 0/2 noisy** models qualify
at native length20 (registered ≥95%). Exact parity stays near chance.
All pad outputs are correct; additional loops cannot rescue parity.
The official confidence criterion chooses tick1 at every tested
length/seed, again near chance. No further training launched.

This is a failure to acquire the published algorithm under our much
smaller CPU setting, **not** evidence against Fan et al.'s method or
against noise after competence. It is not a numerical reproduction of
their published large training run. The official paper already reports
near-perfect parity beyond40 digits when trained to20, using a much
larger architecture and compute budget. See [paper §6.2](https://arxiv.org/html/2409.15647v5#S6.SS2)
and Appendix F; official experiment source imported unchanged.

Mean fixed-n and confidence-adaptive exact sequence accuracy (%), across
the two prespecified paired seeds; each seed tested 128 shared inputs.
Exact includes parity symbol and both pad symbols, as in official code.

| Length (train≤20) | Ordinary fixed-n | Noise fixed-n | Ordinary adaptive | Noise adaptive |
|---|---:|---:|---:|---:|
| 20 | 50.00 | 50.39 | 46.88 | 46.88 |
| 24 | 48.83 | 51.95 | 50.78 | 51.56 |
| 30 | 46.88 | 50.00 | 44.53 | 45.31 |
| 40 | 51.95 | 50.00 | 49.22 | 49.22 |
| 50 | 53.52 | 55.86 | 48.44 | 48.44 |
| 64 | 50.39 | 50.00 | 51.56 | 51.56 |

At length20 fixed-n ordinary seeds100/101 56/128 and72/128,
noise67/128 and62/128. All 128 pad sequences are correct at every
fixed-n evaluation for every seed/length. Even selecting the best
depth *with true labels* as a diagnostic (not a valid inference method)
gives at most 77/128 over all arms and lengths. No evidence for hidden
correct computation being lost specifically to bad stopping.

## Published baseline and declared differences

Fan et al. (ICLR2025) define the parity schedule as one loop per input
bit; the paper describes near-perfect length generalization to beyond40
after training on1–20. It also notes parity is nonconvergent, whereas
addition/copy often converge, so greater latent stability does not
necessarily imply greater parity correctness. Their confidence stopping is
batch-wide minimization of cross-entropy against each loop's own decoded
outputs, not against ground-truth labels. We retained that criterion as
well as the official fixed length-matched depth.

This pilot is 64 hidden dimensions/16 heads/one block, 4,000 updates
with batch16, instead of 256 dimensions/64 heads, 100,001 updates,
batch64. The unmodified official model contains 3,275,590 total
parameters, of which only 50,950 receive gradients/use the no-position
loop; unused stock GPT2 vocabulary and absolute position tables account
for the discrepancy. Total training examples64,000/arm, 100× fewer
than official 6.4M. Active width much smaller as well. Official
training curriculum interval500 → pilot100, max20 unchanged.

The paper Appendix F says exponential moving average with decay .9999
helps parity and binary sum. The pinned released parity YAML leaves EMA
unspecified and schema defaults to False, which was preregistered for
this pilot. This is a paper-vs-release/default distinction, a further
reason not to compare the pilot numerically against the publication
as if it reproduced their exact setting. No pretrained checkpoint
was found in official pinned tree or GitHub releases. Source snapshot
excluded from Git (no top-level license); exact commit/path/hash and
remote provenance recorded in README.

## Controls and evidence

All conditions maintain exact same initial state digest within each seed,
same task-bank hashes, same full recurrent unroll and objective. Noise
only changes previous hidden state before reuse. No-noise wrapper
matches upstream looped_forward bit-for-bit on test; real noisy BPTT
works. Upstream model, data generator, conversion, curriculum untouched.

Trillium job3000435, def-zhijing compute, tri0011, 192 allocated cores,
COMPLETED 00:11:16, exit0. Four CPU processes (4 threads each).
Remote /scratch/memoozd/rrl/ut-published-length-20261202-01.
Official dependencies installed in isolated target (dependency log
retained remotely; original venv untouched). Source and output
hash manifests matched.

Each arm:4000 updates,64,000 examples,22,656,000 forward node-ticks,
464,688,000 attention pair-ticks, masked targets584165 or582909
according to shared seed. All exact training-bank hashes and counts
independently reconstructed by NumPy; all final eval banks reconstructed.
Independent NumPy implementation of actual GPT2 one-layer causal
attention+MLP+input-recall recurrence checks every loop through
length20+20 and40+20 for each endpoint. Fixed-n and adaptive counts
agree exactly (eight replayed banks, every loop greedy count matches; maximum
confidence CE numerical discrepancy 8.94e-8). Raw score curves, active weights,
source hashes and logs in compact result archive; audit.json preserves
all replay differences.

## Decision

No qualification means no fair post-acquisition generalization comparison.
This does not establish that our earlier tiny domain-specific executor is
superior to the published attention model; the task and training regimes
differ sharply. Do not scale these CPU runs blindly to100k. To make a
genuine published comparison, obtain an actual qualified released/full
configuration checkpoint or use a prespecified independently justified
competent smaller baseline. Then a paired continuation could measure
whether noise improves OOD computation rather than acquisition.
