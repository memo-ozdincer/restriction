#!/usr/bin/env python3
"""Inventory already tracked Paper 1 source artifacts without rerunning experiments."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "research/manuscripts/PAPER_1_ARTIFACT_MANIFEST.tsv"
# Intentionally explicit: paper ownership, not agent origin; preserve mixed raw archives.
A = [
    "consequence_circuit", "consequence_critique",
    "consequence_council_20261203/compiled_reward",
    "selection_allocation", "selection_applications", "selection_gfni",
    "selection_native", "selection_racing_tours", "selection_review",
    "selection_rework", "selection_safe_prune", "selection_sat_transfer",
    "selection_scale", "selection_training", "selection_transfer_tours",
    "paper1_abc_logic_20261205", "paper1_compiler_constructive_20261205",
    "paper1_compiler_parity_20261203", "paper1_gl5_bounds_20261203",
    "paper1_hardware_pareto_20261205", "paper1_hardware_steering_20261205",
    "paper1_learned_elimination_20261205", "paper1_obligation_discovery_20261205",
    "paper1_portfolio_autopsy_20261203", "paper1_portfolio_objective_20261203",
    "paper1_postcompile_prune_20261203", "paper1_projection_construction_20261205",
    "paper1_prospective_scheduling_20261203", "paper1_prospective_scheduling_isolated_20261203",
    "paper1_shared_evidence_20261205", "paper1_shared_evidence_live_20261205",
    "paper1_shared_evidence_prep_20261205", "paper1_shared_evidence_scale_20261205",
    "paper1_solver_friendly_constructions_20261205",
    "quantum_cut_ranks_20261205", "quantum_obligations_20261205",
    "quantum_jit_next_20261205/cnot",
]
B = [
    "consequence_routing", "quantum_routing_graphs_20261205",
    "quantum_jit_characterization_20261205", "quantum_jit_refinement_20261205",
    "quantum_jit_next_20261205", "quantum_temporal_projection_20261205",
]
MIX = [
    "alphabound_papers_20261205", "alphabound_residual_20261205",
    "alphabound_temporal_20261205",
]
def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode()
rev = git("rev-parse", "HEAD").strip()
entries = {}
def add(owner, paths):
    for path in paths:
        raw = git("ls-tree", "-r", "-l", rev, "--", path)
        if not raw:
            raise RuntimeError(f"Missing pinned source {path}")
        for line in raw.splitlines():
            fields, name = line.split("\t", 1)
            _, kind, sha, size = fields.split()
            if kind == "blob":
                if name in entries:  # CNOT subsection of mixed quantum root belongs to A.
                    continue
                entries[name] = (owner, size, sha)
add("1A", ["research/experiments/"+p for p in A])
add("1B", ["research/experiments/"+p for p in B])
add("1A+1B source archive (mixed)", ["research/experiments/"+p for p in MIX])
add("1A original checkpoint/source supplements", [
    "research/manuscripts/paper1_compile_before_select/analysis",
    "research/manuscripts/paper1_compile_before_select/figures",
    "research/manuscripts/paper1_compile_before_select/manuscript.tex",
    "research/manuscripts/paper1_compile_before_select/manuscript.pdf",
    "research/manuscripts/math/paper1a_cnot",
    "research/handoffs/portfolio_20261205/PAPER_1A.md",
])
add("1B source draft", [
    "research/manuscripts/math/paper1b_routing",
    "research/handoffs/portfolio_20261205/PAPER_1B.md",
])
add("1A+1B source archive", ["research/manuscripts/paper1_quantum_handoff", "QUANTUM_START_HERE.md",
                               "research/manuscripts/paper1_compile_before_select/MATH_IMPORT_TREE.txt",
                               "research/manuscripts/math/render.sh", "research/manuscripts/math/symbols.tex"])
OUT.write_text(
    f"# Snapshot of tracked evidence at {rev}; no proof of availability of untracked bulk data.\n"
    "owner\tbytes\tgit_blob_sha1\tpath\n"
    + "".join("\t".join((*entries[p],p))+"\n" for p in sorted(entries))
)
print(f"{len(entries)} files indexed in {OUT.relative_to(ROOT)}")
