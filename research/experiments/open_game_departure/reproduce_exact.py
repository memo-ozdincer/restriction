"""Regenerate the deterministic restricted and snapshot abstractions."""

from pathlib import Path
import json
import subprocess
import time
from trace import folder, source

snapshot = source / "snapshot/restricted/snapshot.xsb"
rows = []
for band in [4, 5, 6, 7, 8, 10, 14]:
    for mode in ["bidirectional", "forward"]:
        start = time.monotonic()
        result = subprocess.check_output(
            ["/tmp/open-sok-search", snapshot, str(band), "300000", mode], text=True
        )
        rows.append(
            dict(y=band, mode=mode, result=result, seconds=time.monotonic() - start)
        )
(folder / "band.json").write_text(json.dumps(rows, indent=1) + "\n")
results = [
    subprocess.check_output(
        ["/tmp/open-sok-project", snapshot, str(k), "2000000"], text=True
    )
    for k in range(1, 6)
]
(folder / "projections.txt").write_text("".join(results))
