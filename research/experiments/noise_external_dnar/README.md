# Gaussian noise on the authors' actual DNAR implementation

Source: https://github.com/yandex-research/dnar, pinned revision in
upstream_commit.txt, unmodified source and license vendored in upstream/.
Paper: https://proceedings.mlr.press/v267/rodionov25a.html.
The architecture already uses hard discrete state projections, Gumbel
attention, scalar logic and supervised state transitions. Its MIS
generator is a randomized maximal independent set algorithm, not exact
maximum independent set optimization; never treat its imitation result
as an NP-hard optimum result.

Hypothesis: additional Gaussian noise may be redundant when an
architecture already imposes discrete computational states. Compare
official DNAR training with and without independent .3 Gaussian noise
on continuous node/edge features immediately before its discrete
states bottleneck. Preserve original config, dataset size, optimizer,
temperature/Gumbel settings, teacher forcing, seeds 40–42, 1000 updates,
h=128, batch32, train16/test64. Final checkpoint is primary (rather than
validation selection); also record intermediate validation scores, no
test selection. Noise applied only during training; independent torch
generator, original global RNG stream unaffected. Evaluate the exact
upstream metrics, plus validity/maximality on MIS outputs (separate
from exact imitation). This is a supervised architecture comparison,
not a matched terminal-only comparison with our RL models. A null
gain on an already perfect baseline is a ceiling, not contrary evidence.

The authors' source depends on PyTorch/PyG; install into a dedicated
scratch venv from Alliance offline wheelhouse. No source edits to
upstream; wrapper chooses a forward pre-hook. Pin actual installed
versions and record any compatibility failure or change.
