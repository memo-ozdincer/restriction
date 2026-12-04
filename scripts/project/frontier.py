#!/usr/bin/env python3
"""Read-only frontier navigation and provenance validation. Never launches jobs."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "research/frontier/findings.json"
STATES = {"active_gate", "frozen_evidence", "control_first", "package", "frozen", "culled"}

def load():
    return json.loads(REGISTRY.read_text(encoding="utf-8"))

def validate(data, root=ROOT):
    errors = []
    if data.get("schema_version") != 1:
        errors.append("Unsupported registry version")
    tracks = data.get("tracks", {})
    found = data.get("findings", [])
    ids = [row.get("id") for row in found]
    if len(ids) != len(set(ids)):
        errors.append("Duplicate finding IDs")
    missing = {f"F{i:02d}" for i in range(1,31)} - set(ids)
    if missing:
        errors.append(f"Missing original finding IDs: {sorted(missing)}")
    def path_check(path):
        if not isinstance(path, str):
            errors.append(f"Invalid path: {path!r}")
            return
        f = root / path
        if not f.resolve().is_relative_to(root.resolve()) or not f.is_file():
            errors.append(f"Missing or out-of-repo file: {path}")
    if data.get("originality_audit"):
        path_check(data["originality_audit"])
    for track, row in tracks.items():
        path_check(row.get("document"))
    for row in found:
        fid = row["id"]
        if row.get("track") not in tracks or any(t not in tracks for t in row.get("secondary", [])):
            errors.append(f"{fid}: unknown track")
        if row.get("status") not in STATES:
            errors.append(f"{fid}: invalid disposition")
        if not all(row.get(k) for k in ("title","summary","limit","sources")):
            errors.append(f"{fid}: missing evidence/claim/limit")
        if data.get("originality_audit"):
            o = row.get("originality", {})
            if o.get("disposition") not in {"retained_candidate", "archived"} or not o.get("verdict"):
                errors.append(f"{fid}: missing originality verdict")
            else:
                path_check(o.get("audit"))
                if o["disposition"] == "retained_candidate" and not o.get("retained_claim"):
                    errors.append(f"{fid}: missing narrow retained claim")
        for p in row.get("sources", []):
            path_check(p)
    return errors

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="cmd",required=True)
    ls=sub.add_parser("list");ls.add_argument("--track");ls.add_argument("--originality",choices=["retained_candidate","archived"])
    sh=sub.add_parser("show");sh.add_argument("id")
    sub.add_parser("check")
    sub.add_parser("markdown",help="render the human-readable registry")
    a=parser.parse_args(argv);d=load()
    if a.cmd=="check":
        errors=validate(d)
        if errors:
            print("\n".join(errors),file=sys.stderr);return 1
        print(f"Validated {len(d['findings'])} findings across {len(d['tracks'])} tracks; all evidence paths resolve.");return 0
    if a.cmd=="markdown":
        print("# Findings by frontier track\n\nGenerated from `findings.json` by `python3 scripts/project/frontier.py markdown`. Edit the registry, not this view.\n")
        if d.get("originality_audit"):
            print("**Originality audit:** [decision and shortlist](originality_audit_20261204/README.md). Historical dispositions below describe the original experiments, not current novelty.\n")
            for disposition, heading in (("retained_candidate","Retained originality candidates"),("archived","Archived findings (historical evidence)")):
                selected=[r for r in d["findings"] if r["originality"]["disposition"]==disposition]
                print(f"## {heading} ({len(selected)})\n")
                for r in sorted(selected,key=lambda x:x["id"]):
                    o=r["originality"]
                    print(f"### {r['id']} — {r['title']}\n\n**Originality:** {o['verdict']}. [Audit](../../{o['audit']})\n")
                    if o.get("retained_claim"):
                        print(f"**Retained claim:** {o['retained_claim']}\n")
                    print(f"**Historical disposition:** {r['status']} ({r['track']}). {r['summary']}\n\n**Limit:** {r['limit']}\n\n"+" · ".join(f"[{Path(p).name}](../../{p})" for p in r["sources"])+"\n")
        else:
            for k,t in d["tracks"].items():
                print(f"## {t['priority']} — [{k}]({Path(t['document']).name}) ({t['state']})\n")
                for r in d["findings"]:
                    if r["track"]!=k:continue
                    print(f"### {r['id']} — {r['title']}\n\n**Disposition:** {r['status']}. {r['summary']}\n\n**Limit:** {r['limit']}\n\n"+" · ".join(f"[{Path(p).name}](../../{p})" for p in r["sources"])+"\n")
        return 0
    if a.cmd=="show":
        row=next((r for r in d["findings"] if r["id"]==a.id.upper()),None)
        if row is None:
            parser.error(f"Unknown finding {a.id}")
        print(f"{row['id']} — {row['title']} [{row['status']}]")
        print(f"Owner: {d['tracks'][row['track']]['document']}")
        if row.get("originality"):
            print("Originality:",row["originality"]["disposition"],row["originality"]["verdict"])
            if row["originality"].get("retained_claim"):print("Retained claim:",row["originality"]["retained_claim"])
        print(row["summary"]);print("Limit:",row["limit"])
        print("Evidence:\n  "+"\n  ".join(row["sources"]));return 0
    if a.track and a.track not in d["tracks"]:
        parser.error(f"Unknown track {a.track}")
    for k,t in d["tracks"].items():
        if a.track and a.track!=k:continue
        print(f"{t['priority']} {k}: {t['state']} ({t['document']})")
        for r in d["findings"]:
            if a.originality and r.get("originality",{}).get("disposition")!=a.originality:continue
            if r["track"]==k or (a.track and k in r["secondary"]):
                o=r.get("originality",{}).get("disposition","unaudited")
                print(f"  {r['id']} [{o}; historical: {r['status']}] {r['title']}")
    return 0

if __name__=="__main__":
    sys.exit(main())
