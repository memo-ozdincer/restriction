"""Patch a separate clean checkout of the pinned upstream macro lane."""

from pathlib import Path
import sys


def apply(source):
    p = source / "fess_search.go"
    s = p.read_text()
    anchor = "\t\tif relayPostOn && s.relayPoster() {"
    assert s.count(anchor) == 1
    insert = """		if pocketMode != 0 && s.laneID == 1 && !s.pull && !s.isolated && s.trappedPocket(id) {
            pocketHits++
            if pocketMode == 2 {
                s.deadFrom(id)
                for _, b := range cur { s.occ[b] = false }
                continue
            }
        }
"""
    p.write_text(s.replace(anchor, insert + anchor))
    p = source / "solver.go"
    s = p.read_text()
    assert s.count("type solver struct {") == 1
    p.write_text(
        s.replace(
            "type solver struct {", "type solver struct {\n pocketPatterns [][5]int32"
        )
    )
    (source / "open_pocket.go").write_text(
        (Path(__file__).parent / "pocket.go.txt").read_text()
    )
    p = source / "main.go"
    s = p.read_text()
    anchor = "pprof.StopCPUProfile() // no-op unless profiling"
    assert s.count(anchor) == 1
    p.write_text(
        s.replace(
            anchor,
            'if pocketMode!=0 { fmt.Fprintf(os.Stderr,"pocket-observations %d\\n",pocketHits) }\n\t'
            + anchor,
        )
    )


apply(Path(sys.argv[1]))
