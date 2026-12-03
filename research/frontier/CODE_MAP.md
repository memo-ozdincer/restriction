# Codebase map and consolidation contract

## Stable layers

| Layer | Canonical location | Rule |
|---|---|---|
| Controlled released RLVR baseline | [verl](../../verl), [existing project scripts](../../scripts/project), [AGENTS](../../AGENTS.md) | Preserve for reproduction. New interventions behind opt-in flags or in isolated experiments with tests; no sweeping refactor. |
| Data and exact proof checks | [data](../../data), [Lean tools](../../verl/lean), [prior experiment specs](../../experiment_specs) | Same theorem contexts, verifier and configuration unless registered otherwise; never derive training blocks from test set. |
| Experimental standalone programs | [experiments](../experiments) | Each directory owns its source, config, results, checksum, provenance and exact verifier. Do not move historical directories to a new layout. |
| Research evidence + decisions | [research](..), [DECISIONS](../DECISIONS.md), [PROJECT_STATE](../../PROJECT_STATE.md) | Chronological provenance retained; active track docs are curated entrypoints. |
| Active frontier | [this directory](README.md), [registry](findings.json) | New proposals link finding IDs, track owner, exact previous controls, and result. |
| Remote operations | [CPU](../../cluster/TRILLIUM_CPU_QUICKSTART.md), [GPU](../../cluster/TRILLIUM_GPU_QUICKSTART.md) | Login-shell Slurm, def-zhijing if associated, isolated scratch dir, hash sources, no duplicate submission or disruption. |
| Bulk / recovery | [handoff](../../CONTINUE_ELSEWHERE.md), [recovery](../recovery), [release evidence](https://github.com/memo-ozdincer/restriction/releases) | Large weights/logs not silently committed; tracked manifest may describe local-only material, not guarantee backup. |

## Reuse procedure

1. Run `python3 scripts/project/frontier.py show Fxx` to identify evidence and relevant owner.
2. Read track's reusable entrypoints, original plan and verifier, and source hash; inspect existing jobs/results before allocating.
3. Write a new plan using [registration template](EXPERIMENT_TEMPLATE.md), then a minimal versioned adapter or script; preserve historic source unchanged, pin imports by commit and path. If importing an external runner from old experiment, record exact SHA and CLI. 
4. Execute bounded gate only, verify independently and document all failures. No expensive compute simply to reproduce a spectacular aggregate.
5. Update owner track and registry only when evidence changes; update decision log for discrepancies and PROJECT_STATE at milestone. Run `frontier.py check` prior to commit. Use existing repo conventions for tests and review staged paths for secrets. Never force-push.

The index is for navigation and provenance, not an experiment runner: listing a gate does not submit, download, or execute a model. No new framework or dependency needed. Existing exact verification scripts remain canonical.
