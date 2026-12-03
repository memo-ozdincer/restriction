# Actual formal mathematics: repeated complete failures increase after ordinary RL, but do not imply broad recoverable pass@N

Registered evaluation-only audit, no training or new proof generation. Four original matched C0/C1/C2/C3 banks, each 467 roots×128 =59,776 exact draws; source archive hashes independently matched prior inventory. First original logged occurrence of duplicate mathd_algebra_141, as previous near-miss audit. Literal verified proof body only, fixed theorem/context/environment. A repeat is excluded only after earlier unambiguous Lean rejection; no approximate equality, no failure-prefix blocking, no uncertain verifier failures. No contradictory identical body later accepted in any condition.

| Policy | Repeat verified failures | Fraction of draws | Fraction of tokens | Repeat probability on independent last64 after first64 archive | Repeat failures among roots unsolved at128 |
|---|---:|---:|---:|---:|---:|
| C0 base |495|0.83%|0.60%|0.86%|1.42%|
| C1 ordinary GRPO |5701|9.54%|7.74%|10.35%|19.12%|
| C2 RTU |665|1.11%|0.79%|1.25%|2.10%|
| C3 RRL |1379|2.31%|1.63%|2.30%|4.40%|

C1 62 roots have ≥32 repeated verified failures vs C0 0, RTU 2, RRL 6. Worst C1 root mathd_numbertheory_435 repeats97/128, unsolved by any arm. The independent later-half rate avoids interpreting only in-sample repetition as future waste. C1 all-outcome repeat count13,536 (many **successful** repeats, not undesirable to remove from training). Exact duplicate verifier caching can eliminate repeat calls without changing generation or training; this is distinct from sampling conditioned on absence of previous failures.

## Finite-bank accepted-draw filtering cannot prove generation savings

Keep successes in full and filter repeated literal failures only. Compare first K original versus first K retained in same 128 actual samples. All source generations remain charged; censor roots with fewer than K retained and no success. An exact conditional sampler, not ordinary rejection generation, is required for actual proposal saving.

| Policy | Raw pass@32 /467 | Filter pass@32 lower–upper | Raw pass@64 | Filter pass@64 lower–upper |
|---|---:|---:|---:|---:|
| C0 |269|269–269|271|271–271|
| C1 |270|270–271|273|274–282|
| RTU |273|273–273|275|276–276|
| RRL |273|273–273|277|277–277|

At K32, C1 average raw generations consumed34.52 for retained32 (or censored), so observing a filtered improvement would not be an equal-generation comparison. The finite bank offers practically no confirmed pass@N gain, despite substantial C1 repeated failures. Censor upper values are bounds, not observed solves.

## Individual real proof witnesses

C1 amc12a_2003_p25 first accepted at raw118th draw, retained55th (63 earlier verified literal duplicates eliminated). The most repeated failed body occurs22 times, repeatedly specializes the same hypotheses then finishes linarith. Accepted proof uses a genuinely different set-image witness and final nlinarith. Evidence: witnesses.json, candidate indices and exact original proposal ID. This does not mean a conditional generator would solve on its55th proposal, or that literal duplicate avoidance teaches the proof.

Cross-policy matched audit: of 53 C1 unsolved roots with ≥32 failed repeats, C0 solves1, RTU1, RRL2. All467: C0 solved276, C1 275, RTU277, RRL277. C1 loses2 roots relative to C0, gains1. The highest-repeat lost C0 root numbertheory_notequiv2i2jasqbsqdiv8 has61 repeated C1 failures; accepted raw draws C0=48, RTU=76, RRL=13. C1 most repeated proof (12 times) introduces h, specializes h 2 4 and h 2 6, ends tauto; RRL accepted proof retains h 2 4 but uses h 2 0 and h 4 0, ends omega. Different verified proofs exist in other policies, but this is **not broad lost-access evidence**: most C1 high-waste unsolved roots are also unsolved by other models at128. Exact lowest-level text does not determine which mathematical modes are represented.

## External raw model pair

Pinned WM8-SFT/GRPO datasets each488 roots×32 =15,616 draws, hashes matched. No compiler verdicts in these raw files; missing/null outputs counted separately. Entire non-null Lean code repeated:
- SFT 2,452/14,646 =16.74%, null970 (653 repeated nulls).
- GRPO 3,630/15,137 =23.98%, null479 (267 repeated nulls).

This corroborates increased literal code concentration after RL in a second model pair, not repeated *failed* proofs, and protocols differ from internal corpus. The separate public labeled parquet contains other models and is deduplicated; no fabricated verdict joins.

**Decision:** keep concrete failure repetition increased by ordinary RL and reduced by earlier exclusion variants; cull broad formal-math pass@N/speed benefit from these finite banks. Failure-only conditional sampling may be suitable when actual wrong-output mass is high, as in the small controlled pointer task, but literal body repeats are modest on the overall proof panel and no original token paths are present. A future real LLM implementation would need exact full-generation token identities and live deterministic verifier, rather than test-derived bans. No theorem from this evaluation used for training, no claim of erased semantic capability.
