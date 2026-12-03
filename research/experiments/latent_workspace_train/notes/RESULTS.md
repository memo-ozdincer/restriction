# Frozen explicit notes on the latent-training holdout

All three arms use the released Ouro-1.4B weights and the training study's exact 26 structural program families, two source versions per family. The ordinary program receives the same demo, source, comment and query as the full-source training comparator. The explicit arm produces one greedy line describing the three registers before learning which downstream questions will arrive. The answerer sees the demonstration, the register printout and the comment, then each independent query. An oracle arm supplies the exact final registers in the same format. None of these three arms received updates.

| Endpoint | Ordinary cached source | Generated note only | Exact register note |
|---|---:|---:|---:|
| Direct and +1 answers | 193/312 | 190/312 | 311/312 |
| Both source versions correct on a changed direct/+1 query | 7/70 | 10/70 | 70/70 |
| Both versions correct on a preserved direct/+1 query | 78/86 | 74/86 | 85/86 |
| All six direct/+1 queries correct | 6/52 | 11/52 | 51/52 |
| Held-out +2 answers | 80/156 | 95/156 | 154/156 |
| Both versions correct on a changed +2 query | 2/35 | 5/35 | 35/35 |
| Both versions correct on a preserved +2 query | 32/43 | 37/43 | 41/43 |
| All three +2 queries correct | 6/52 | 11/52 | 50/52 |

All 52 notes were parseable. Eleven supplied the exact final triple. On direct/+1 questions, **312/312 answers** agreed with applying the query to the model's own note. This includes the notes with errors. For +2, 154/156 answers agreed with the note. Source input sometimes supplied a correct pair whose note lost it, even if only one of three registers was queried. The more frequent complete suites under the note arm reflect correlated answers from one prepared source. Counts share 26 program families.

**Two raw decisions.** In family 1 an edit changes initial y from 7 to 6. The program copies y into x and later resets y to 7. Asked for x+1, the source gives 8 and 3; the two notes give 8 and 7, both correct. In family 2 the reverse happens. Source correctly gives 2 and 8 for x+1 after copying different original z values. Its notes instead say x is 1 and 2, yielding 2 and 3. The note can preserve an edit or commit to the wrong value earlier. [Paired examples](witnesses.json)

## Charged preparation and serial queries

| Number of native queries | Cached source, mean ms | Explicit note, mean ms | Cached source, mean block-tokens | Explicit note, mean block-tokens |
|---:|---:|---:|---:|---:|
| 1 | 177.8 | 522.0 | 10,327 | 18,391 |
| 2 | 237.0 | 581.3 | 11,047 | 19,111 |
| 4 | 355.0 | 699.7 | 12,487 | 20,551 |
| 6 | 473.0 | 818.0 | 13,927 | 21,991 |

The resident reusable answer cache averaged 78,703,695 bytes (75.1 MiB) for the entire source and 58,982,400 bytes (56.25 MiB) for the note. These are actual K/V tensor storage lengths at 24 layers × four recurrent passes. They exclude model weights and any concurrent preparation caches. The ordinary arm performs the program prefill and then appends six comment tokens as a second call; a single full-prefix prefill can improve its time further. The note arm is charged the source prefill, all free note decoding and its own answer-cache prefill. Roughly 59 ms per subsequent request in both arms made the observed difference primarily preparation. Timings sum synchronized, warmed, batch-one inference steps on a single H100. They are specific to this eager implementation with copying of cache lists and diagnostic recording, with no network, request parallelism, or prompt tokenization outside the measured model calls. No production latency estimate or claim about the trained latent slot implementation follows. The raw panel includes all 52 per-source resource measurements.

Job 1474674 ran on trig0037 for 2m36s under def-zhijing/debug on Trillium GPU. Script wall time was 131.07 seconds. Local base at staging b814b4146b832d7218abd18847364cbb78724cac with simultaneous unrelated work in the checkout. PyTorch 2.8.0+cu128, Transformers 4.57.6, BF16 eager attention, frozen model revision 574fa66cb8bf5abdc979642d01cf2b79b16bfab1. All 27 first-world cached vs full-prompt checks matched the native top token, largest difference among numeric logits 0.25 in BF16. The full human-readable inputs, greedy output token IDs, logits for all digits, note text, generated token IDs and real cache lengths are recoverable from raw.json.gz and the common test.json. SHA-256 of the test panel is 86f5096f013e56916f1c568792aa5cd2792183ed869e33bae6ae9491267acebb. Mark +2 as an unseen consumer for the training study only; the frozen model sees no training here.

[Registration](PLAN.md) · [Shared fixture and prompt logic](../data.py) · [All measurements](raw.json.gz) · [Aggregate and denominator checks](summary.json) · [Runtime provenance](input.sha256) · [Scheduler evidence](accounting.txt). For a GPU worker, use ssh trillium, stage data.py, test.json, panel.py, frozen.py, notes.sbatch and this plan, and submit notes.sbatch through Slurm. Original scratch folder is /scratch/memoozd/rrl/workspace-note-comparator-20261203. Locally run summarize.py and witness.py after retrieving raw.json.gz.
