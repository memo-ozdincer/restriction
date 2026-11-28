"""Verify paired task/compute provenance and print descriptive result panel."""
from pathlib import Path
import sys
import json
import numpy as np

MODES=("serial","random","learned","learned-switch")
SEEDS=(42,43,44,45)


def main(directory):
    records={(mode,seed): json.loads((Path(directory)/f"{mode}-{seed}.json").read_text())
             for mode in MODES for seed in SEEDS}
    for seed in SEEDS:
        group=[records[mode,seed] for mode in MODES]
        for k in ("init_sha256","parameter_count","training_graph_sha256",
                  "training_episodes","recurrent_ticks","router_calls","training_noise_sha256"):
            assert len({r[k] for r in group}) == 1, (seed,k)
        for ticks in (4,8):
            for split in ("1-3","4-5","6-7"):
                assert len({r["final_evaluation"][f"serial-{ticks}"][split]["graph_hash"]
                            for r in group}) == 1
        for r in group:
            assert sum(r["training_records"][-1]["route_counts"]) == r["recurrent_ticks"]
        assert records["learned",seed]["pre_switch"] == records["learned-switch",seed]["pre_switch"]
    for phase in ("pre_switch","final_evaluation"):
        for condition in ("native-4","native-8","serial-4","serial-8",
                          "native-4-noise","native-8-noise","serial-4-noise","serial-8-noise"):
            print(phase, condition)
            for mode in MODES:
                panel=[]
                native = mode
                if mode == "learned-switch":
                    native = "learned" if phase=="pre_switch" else "serial"
                for split in ("1-3","4-5","6-7"):
                    key=condition.replace("native", native)
                    phase_results=[records[mode,seed][phase] for seed in SEEDS]
                    if phase=="pre_switch":
                        phase_results=[r["evaluation"] for r in phase_results]
                    trials=[r[key][split] for r in phase_results]
                    counts=[r["hits"] for r in trials]
                    panel.append(f"{100*sum(counts)/sum(r['n'] for r in trials):.2f}% {counts}")
                print(mode, " | ".join(panel))
    print("Matched init, task stream, evaluation panels and primitive recurrent counts verified.")

if __name__ == "__main__":
    main(sys.argv[1])
