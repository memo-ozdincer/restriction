"""Recreate both tie-break sweeps directly from the original tracked seed."""
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parents[1]/'alchemy_compression'
with tempfile.TemporaryDirectory() as d:
    tmp=Path(d)
    arms=json.loads((SOURCE/'seed42.json').read_text())['arms']
    ordinary,=[arm for arm in arms if arm['name']=='ordinary']
    weights=tmp/'weights'
    weights.write_text(' '.join(map(str,ordinary['weights']))+'\n')
    roots=tmp/'roots'
    words=json.loads((SOURCE/'seed42.dataset.json').read_text())['test']
    roots.write_text(''.join(' '.join(map(str,[len(w),*w]))+'\n' for w in words))
    for arm in ('tie','classical_tie'):
        subprocess.run(['c++','-std=c++17','-O3',HERE/(arm+'.cpp'),'-o',tmp/arm],check=True)
        raw=tmp/(arm+'.jsonl')
        cmd=[tmp/arm,weights,roots,raw] if arm=='tie' else [tmp/arm,roots,raw]
        subprocess.run(cmd,check=True)
        (HERE/(arm+'.jsonl.gz')).write_bytes(gzip.compress(raw.read_bytes(), compresslevel=6, mtime=0))
    with (HERE/'tie_summary.json').open('w') as summary:
        subprocess.run([sys.executable,HERE/'audit_tie.py'],stdout=summary,check=True)
