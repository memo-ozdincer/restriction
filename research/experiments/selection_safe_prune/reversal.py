"""Check the effect of inverse symmetry on the complete four-wire population."""
from collections import Counter
import json
from pathlib import Path

from published import dist, inverse, lmc, missing

counts = Counter()
witness = None
for matrix, distance in dist.items():
    backward = inverse(matrix)
    original = missing(matrix)
    reversible = max(original, missing(backward))
    published = lmc(matrix, use_transpose=True)
    combined = max(published, original)
    strengthened = max(combined, reversible)
    assert strengthened <= distance
    counts["maps"] += 1
    counts["improved_by_inverse"] += reversible > original
    counts["missing_exact"] += original == distance
    counts["reversible_exact"] += reversible == distance
    counts["combined_exact"] += combined == distance
    counts["combined_reversible_exact"] += strengthened == distance
    if witness is None and combined < distance == strengthened:
        witness = dict(rows=matrix, distance=distance, forward=original, backward=missing(backward), lmc=published)
Path(__file__).with_name("reversal.json").write_text(json.dumps(dict(counts=counts, witness=witness), indent=2) + "\n")
