# Research frontier — December 4, 2026

**Ambition directive:** [Preserve the frontier prizes, not failed recipes](AMBITION_RESET_20261204.md). Originality archival is not research-topic closure.

**[Originality audit and retained shortlist](originality_audit_20261204/README.md): six of 49 numbered findings retained as provisional candidates; 43 archived.** [Full findings archive](FINDINGS.md). Historical experimental statuses do not authorize new work.

**Track I:** [charter](TRACK_I_CHARTER.md). Its two first-contact proposals remain untested.

**Independent mathematical programs (2026-12-04):** [Quantum Circuit Mathematics](QUANTUM_CIRCUIT_MATHEMATICS_CHARTER.md) pursues new mathematics; [AlphaBound](ALPHABOUND_CHARTER.md) pursues better learned mathematical discovery across domains. Neither gates the other.

**Coordinated barrier crossing:** [Track II-B historical charter](TRACK_II_CHARTER.md) · [status](TRACK_II_STATUS.md). Its existing scope is unchanged; former II-A is governed by the independent AlphaBound charter.

**Latest strategic directive:** [Moonshot council charter](moonshot_reorientation_20261203/CHARTER.md) supersedes the exclusive focus lock and approval sequencing below; historical evidence and manuscript locks are unchanged.

**Governing big-picture charter:** [Capability geometry and stability–composability](RESEARCH_CHARTER.md). Individual optimizer/latent mechanisms are narrow experimental probes, not research goals.

**Start here, not at the chronological project log.** Current branch: `work/coding-state-exposure`. The released Lean trainer remains a controlled historical baseline, not the place to implement unrelated frontier experiments.

**Latest design panel:** [focused experiment selection and critique](panel_20261203/README.md).

## Historical research contracts (superseded by Track I/II charters and originality audit)

| Priority | Track | Status | First decision |
|---|---|---|---|
| 1A | [Optimizer-induced forgetting and recurrent stability](01_optimizer_retention.md) | Active, scale-check first | Does a genuine optimizer-state-only perturbation selectively erase long computation on a non-toy recurrent model? |
| 1B | [Latent interfaces and compositional reuse](02_latent_interfaces.md) | Active, diagnostic before architecture | Can a native representation interface retain reusable information without external discrete orchestration? |
| 1C | [Tail-capability acquisition and retention](03_tail_acquisition.md) | Conditional, control first | Does conditional RL outperform matched self-generated success likelihood with retention anchors on the same acquired hits? |
| 2A | [Compile-before-select and portfolio engineering](04_portfolio_engineering.md) | Package; one conditional bet | Is a new draft genuinely good after finishing, at equal end-to-end work? |
| 2B | [Certified bounds and exact search](05_certified_search.md) | Package; meta-pivot on separate approval/gate | Can a certified bound pay for itself on actual untouched workloads? |
| 3 | [Frozen witnesses, failed directions, and stop rules](06_frozen_and_culled.md) | Frozen or retired | Do not relaunch without a new discriminating observation and a frontier consequence. |

[Human-readable sorted findings](FINDINGS.md) · [Finding registry](findings.json) is the canonical crosswalk to the 30 numbered findings from the preceding synthesis plus subsequent engineering addenda. [Strategic triage source and decisions](STRATEGY.md) records the user's redirection and our corrections; [execution queue](QUEUE.md) states the next gates, not jobs already run.

## Code and reproducibility

- [Code map and launch discipline](CODE_MAP.md): where to find frozen checkpoints, actual trainers, verifiers, and approved experimental seams.
- [Experiment registration template](EXPERIMENT_TEMPLATE.md): prerequisite for new execution.
- `python3 scripts/project/frontier.py list --originality retained_candidate` — shortlist.
- `python3 scripts/project/frontier.py list --originality archived` — historical evidence.
- `python3 scripts/project/frontier.py list` — all original tracks and findings.
- `python3 scripts/project/frontier.py show F06` — exact witness, caveat and source entrypoints.
- `python3 scripts/project/frontier.py check` — validate IDs, track ownership, and referenced local files.

Old experiment directories are intentionally **not renamed or moved**. Their imports, source fingerprints, replay scripts, relative links and published release identities are provenance, not clutter to rewrite. Consolidation is via stable finding IDs, track-owned manifests and an executable index. New work gets a unique dated directory under `research/experiments/` (or a track-specific new package only after demonstrated need), with a link from its owner track and registry. Do not copy historical code simply to organize it, and do not change the historical method to make a new result look better.

## Research law

Terminal correctness is non-negotiable. Native and assisted inference are separate. Primary endpoints are exact whole outputs and real system cost; internal proxies are diagnostics. No claim that a particular hidden-space mechanism follows uniquely from observed success. No P=NP or "no precedent anywhere" claim. An attractive mechanism that loses to strong classical/ordinary controls is an informative cull, not a frontier launch.

[Historical project state](../../PROJECT_STATE.md) · [Migration handoff](../../CONTINUE_ELSEWHERE.md) · [Decision log](../DECISIONS.md) · [CPU quickstart](../../cluster/TRILLIUM_CPU_QUICKSTART.md) · [GPU quickstart](../../cluster/TRILLIUM_GPU_QUICKSTART.md)
