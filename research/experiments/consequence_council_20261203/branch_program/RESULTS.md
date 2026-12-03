# Learned addressing transplant does not unlock data-dependent program acquisition

Registered `PLAN.md`; actual 192-core Trillium CPU job3012433 (def-zhijing, debug, tri1190, 47s, COMPLETED 0:0), 8 one-thread arms. Each 6000 updates B128, 768,000 fresh roots, 2,304,000 recurrent controller calls, and 12,288,000 attention-pair accesses including final readout; sampled-RL arms each 49,152,000 complete terminal proposals. Same controller RNG initialization, same data, same source head. Entire raw archive checksum confirmed before unpacking; see scheduler_and_artifact.txt. Source certified head from old terminal-CE checkpoint; all new RL arms use terminal binary pair reward only. Dot arm carries unused inert random weights for matching RNG, active parameter count smaller.

| Address interface | n4 T3 exact RL /128 | n4 T3 exact CE /128 | n8 T3 exact RL /128 |
|---|---:|---:|---:|
| Random trainable |20|17|11|
| Imported trainable |20|15|14|
| Imported frozen |19|9|16|
| Fixed bit-dot |20|17|17|

Changed-instruction pair native gate failed in every arm (only one pair correct in random RL, none others). No n16+ extrapolation after preregistered gate. RL achieves modestly higher expected reward than CE in this setting because its group-normalized objective can concentrate on shortcut outcomes; not a claim of acquisition. For the frozen imported head, true address+state intermediate readout jointly correct on 40,14,19 of 128 examples at successive ticks; dot RL 46,14,20, scratch RL 36,14,20 and transplant RL 39,16,20. No condition learns a dependable first operation from the long terminal task, not merely late reuse failure. Independent scalar interpreter checks every saved path and terminal reward. **Cull learned-address transplant as a consequence for this task and stop.** The certificate applies only to hard valid query IDs, not arbitrary continuous generated addresses; exact imported head cannot supply hidden instruction semantics or guarantee correct generated queries. No further T1 training (would change task and merely reproduce already-known local/global distinction).
