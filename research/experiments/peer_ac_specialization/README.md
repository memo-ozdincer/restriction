# Peer exposure followed by ordinary specialization: original AC family

[Pre-registered plan](PLAN.md), [exact submitted plan](PLAN_SUBMITTED.md).
Tested whether gains from the original matched peer bank improve upon
removal followed by ordinary root-only terminal RL. Reused exact
source bank and prior persistent controls from
[gateway mechanism](../ac_gateway_mechanism/README.md). Same 600 ordinary
common updates, 600 matched own/peer exposure then 300 ordinary,
horizon64, 8x32, four seeds42–45. Continuous RNG and archive, no
new source collection. Every common digest and six cumulative
100-update logs reproduce persistent exposure exactly through switch.
All 21,832 prior terminal snapshot certificates independently replayed
before training. Every successful training/evaluation path replayed,
further 1,241 stored win/fail paths (52,995 moves) independently checked
locally. 24 remote result SHA checks matched. Job 2978507 completed
exit0 36s, account def-zhijing, compute.

| Mode | Representative barrier /4096 | Control /4096 | Moderate /10240 | Exact nonrep test group mean |
|---|---:|---:|---:|---:|
| Extra ordinary |128|1231|1987|14.61%|
| Own at switch |405|867|1529|17.81%|
| Own persistent |333|874|1475|18.00%|
| Own→ordinary |319|843|1228|18.42%|
| Peer at switch |301|1221|2304|16.05%|
| Peer persistent |553|1427|2475|21.75%|
| Peer→ordinary |539|1820|2207|20.61%|

Exact peer nonrepresentative heldout success improved after switch
in three of four seeds (7.53→13.45%, 11.30→17.50%,18.26→26.53%,
27.10→24.97%), beating the ordinary extra control in 3/4 seeds.
Persistent peer exposure remains slightly better on barrier mean and
moderate; switch is stronger on controls. Peer switch vs own switch
aggregate improvement persists but not every seed. Excluding historical
group8 exact mean (remaining nonrepresentative test roots):
peer switch21.10%, persistent22.22%, own switch19.41%. At switch
peer entry22.32%, final27.03%, persistent30.16%. Ordinary specialization
is not necessary for unassisted improvement, and no evidence supports
claiming it universally improves persistent peer experience. The
fixed schedule was not chosen using heldout information. All barrier
roots are within one cyclic family, not cross-family generalization.

[Summary](summary.json), [independent replay/aggregation](verify.py),
[source manifest](sources.sha256), [result manifest](results.sha256),
[scheduler evidence](scheduler_evidence.txt). Submitted source plan
hash refers to PLAN_SUBMITTED.md (PLAN.md later documents job ID).
Inputs common/ and prior/ are tracked in original gateway mechanism
directory and are not copied twice into this repo. Source archive
local /tmp/peer-ac-specialization-20261130.tar.gz and remote
/scratch/memoozd/rrl/peer-ac-specialization-20261130/source.tar.gz.
