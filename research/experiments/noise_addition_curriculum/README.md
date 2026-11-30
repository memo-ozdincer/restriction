# Full-word addition without the output-prior shortcut

## Registered diagnostic (before training)

The preceding full-addition qualification on balanced carry-lag sampling
failed: all four ordinary policies collapsed to constant sums 31 or 32,
despite tens of thousands of terminal rewards. Hypothesis: uniform
operand sampling removes the concentrated whole-word output prior;
shorter exact arithmetic tasks in a shared width1–5 curriculum supply
sufficient early binary-terminal credit to acquire a compositional
addition procedure. This changes training-task distribution relative
to the earlier failed pilot; within this panel all arms share precisely
the same curriculum and reward.

Copy the previous full-word architecture and verifier unchanged. One
exact terminal reward for all output bits correct; no per-bit feedback,
teacher, partial reward, or supplied intermediate carries. At update j,
max training width = min(5, 1 + floor((j−1)/300)); draw one width
uniformly from 1..max using the task random stream; sample every input
bit and initial carry independently uniformly. This gives 300 updates
at width1, then gradual mixing up to width5 at update1201. Every model
retains access to width1–5 thereafter. Same six recurrent ticks, batch24
×16 rollouts, channels16, Adam lr .003 as previous qualification.
Run common ordinary first2400 updates. Qualification requires each
seed achieve at least 80% exact mean full-word success on a fixed
512-sample independent width-five uniform-operand bank at six ticks
(and nonconstant greedy outputs). This is a predeclared practical
competence gate, not a claim of optimum. If it fails, report and stop,
rather than search arbitrary schedules or interventions.

If all four seeds qualify, compare fixed, hidden-noise .1/.3, calibrated
.3 logit noise, all from the common ordinary prefix through update4000.
The full-word reward and input generator are identical across arms;
all calibration and active/padded recurrent work charged uniformly,
with matched node counts by shared width stream. Evaluate clean
native six ticks and sweeps to64 on width5/8/16/32, random operands
(primary), balanced and all-propagate stress (secondary). Log exact
word success and diagnostic per-bit accuracy. Distinguish extra
inference compute from native competence. No treatment execution
until qualification passes.

## Qualification outcome: partial success, panel gate fails

All six implementation tests pass. Ordinary 2401-update qualification
runs now show one seed with genuine full-word addition competence,
where all earlier structured-sampling runs gave a constant prediction.
The preregistered all-four seed competence gate fails; no intervention
was run in this panel.

| Seed | Width5 random, 6 ticks | Width1 random, 6 ticks | Width5 balanced, 6 ticks |
|---|---:|---:|---:|
| 42 | 22.40% | 77.7% | 40.8% |
| 43 | 96.90% | 99.9% | 89.4% |
| 44 | 2.73% | 53.5% | 12.5% |
| 45 | 6.64% | 77.7% | 17.4% |

Seed43 learned high native performance without per-bit supervision,
and showed partial input-width transfer: balanced width8 at12 ticks
63.7%, width16 at32 ticks33.8%, width32 at64 ticks13.2%. At the
common 2400-update fork it achieved 97.2% exact width-five uniform-
operand success. By contrast the other seeds get trapped in less
effective procedures even with curriculum, so ordinary learning is
possible but unreliable under this joint-terminal objective.

Only a newly framed selected-seed mechanistic test could study this
single successful model without misrepresenting treatment prevalence.
This existing panel is not run as a noise comparison. All four compact
raw ordinary qualification records saved in qualification/. Reproduce:
```sh
for seed in 42 43 44 45; do
  OPENBLAS_NUM_THREADS=1 python3 run.py --mode fixed --seed "$seed" --out "/tmp/curriculum-$seed.json" --updates 2401 --prefix 2400 --eval-n 512
done
```
