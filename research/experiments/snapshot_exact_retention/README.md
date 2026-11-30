# Snapshot-reuse exact continuation and capability destruction

Registered before running. Historical same-observation snapshot seed42
learned a very strong long-range calculation despite six-tick training.
The previous fragility experiment used the analogous hidden-noise seed,
not this same-snapshot seed, and reset Adam. Question: is the snapshot
policy similarly fragile, and is the cause continued terminal-gradient
training, removing the intervention, or residual optimizer momentum?

Reconstruct the original 600-update snapshot trajectory (100 ordinary,
500 same-observation reuse) with its original code and random streams.
Compare archived weights, integer win counts, and fixed-bank long18.
Historical platform numerical differences are recorded, not hidden. All
continuations fork the actual reconstructed state (weights, Adam m/v,
step, all five RNGs); require exact fork hashes. Frozen historical policy
is an inference reference only, not a trained comparator. Six conditions:

- same-retain, fixed-retain: continue reuse / stop noise and reuse using
  original moment state and step counter.
- same-reset, fixed-reset: identical environment and computed proposals,
  but restart Adam moments and counter (1-based continuation).
- fixed-skipzero: retain original optimizer, skip the entire parameter and
  moment step when the batch's centered gradient is exactly zero. Adam's
  bias-correction counter advances only on actual update; isolate the
  effect of momentum-driven updates without new reward-bearing gradients.
- fixed-momentum-only: evaluate the same ordinary training proposals and
  compute gradients, discard them and apply zero gradient with original
  Adam; tests if optimizer inertia alone can erase the acquired dynamics.

All arms use the same archive bank work and 200 continuation updates;
ordinary archive mode still precomputes every donor, making budget match.
Use original four paired seeds 42–45 (historical mechanistic cases, not
population estimate). Record every step's nonzero gradient, actual drift,
first nonzero step, zero-gradient parameter updates, gradient and step norm;
evaluate 0,1,5,10,20,50,100,200 at fixed 6/18/32 ticks on old banks plus
independent stress boards. Test only original clean inference. Primary
long18 and fresh long32, original native6 retention; compare entire
curves rather than selected peaks. If reconstruction fails to reproduce
historical exceptional behavior, retain report but do not attribute
historical fragility to exact same checkpoint.
