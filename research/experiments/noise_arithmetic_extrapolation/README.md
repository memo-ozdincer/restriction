# Frozen arithmetic extrapolation beyond 32 bits

Registered before running. The first-wave 0.30-noise models score 99.5%
on balanced 32-bit carry at 48 ticks versus ordinary 75.5%, 88.0% on
full-width propagation at 64 ticks versus 61.6%. Question: did the
intervention produce a recurrent algorithm that persists to much longer
arithmetic chains, or only a finite length gain? Freeze all five arms/four
seeds, no selected model. Generate fresh balanced and full-propagation
banks at widths 64,128,256; validate via Python arbitrary-precision
integers plus scalar ripple arithmetic. Output final carry, not full sum.
Probe at exactly width+1, 2width and 4width+4 ticks, plus original six
ticks as structural floor. Fixed same inference budgets across arms.
Print exact expected accuracy and sampled/greedy counts, no oracle
selecting best ticks. 128 independent examples per split; same across arms.
No new training. Source policies from first-wave checksummed artifacts.
