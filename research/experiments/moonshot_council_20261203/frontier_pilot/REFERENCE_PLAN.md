# Actual external trained-9 benchmark calibration (registered before inference)
Run jgalego/trm-sudoku-extreme 30156fa12589440ab3c89ac2de1472e49335a8aa,
5.03M parameters, public independent TRM port of upstream c011037, trained on
Sudoku-Extreme9 supervised solutions. Pinned config/source/weights SHA256.
This is NOT a fair cross-size or outcome-only training comparison. It
calibrates the exact same public hardest 128 questions and confirms strong
published learned methods solve them; differentiates task hardness from
trivial classical singles. Use author faithful BF16 recurrence and all 16
supervision steps at evaluation, no early halt, no test augmentation, no
repair or given copying to predictions. Independent complete-board validity.
Save raw per-step outputs at each step, per-tick exact scores. No training.
One H100 at most15min, independent job; do not modify native training run.
