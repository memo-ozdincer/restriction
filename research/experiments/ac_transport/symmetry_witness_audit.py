"""Transport known native substitution routes across each nuisance symmetry.

For every transformed root follow the *same sequence of canonical states* as
the parent's published verified native solution, selecting the first legal
action whose exact native successor has the required mathematical canonical
state. This is a proof of equal-length feasible native route, not minimality.
"""
import json,time
from pathlib import Path
from transport import *
from audit import legal

def transport_native(parent,root):
    p=tuple(tuple(w) for w in parent['root'])
    q=tuple(tuple(w) for w in root)
    assert canonical(p)==canonical(q)
    cert=[]
    for z in parent['native_witness']:
        p=step(p,z);target=canonical(p)
        if canonical(q)==target:
            # A native route may omit an exact/canonical no-op.
            continue
        found=None
        for m in legal(q):
            a=step(q,m)
            if canonical(a)==target:
                found=(m,a);break
        if found is None:return None
        cert.append(found[0]);q=found[1]
    if not trivial(q):return None
    target,ops,peak=replay(tuple(tuple(w) for w in root),cert)
    assert trivial(target)
    return cert

def successors(p):return {canonical(step(p,m)) for m in legal(p)}

def main():
    p=Path('/tmp/ac-transport-full')
    initial=json.loads((p/'panel.json').read_text())['records']
    followup=json.loads((p/'followup-panel.json').read_text())['records']
    parents={r['parent']:r for r in initial if r['label']=='parent'}
    roots=[r for r in initial if r['label']=='symmetry']+[r for r in followup if r['label']!='matched_image_train']
    results=[];t=time.monotonic()
    for r in roots:
        parent=parents[r['parent']];a=tuple(tuple(w) for w in parent['root']);b=tuple(tuple(w) for w in r['root'])
        a_s=successors(a);b_s=successors(b)
        cert=transport_native(parent,r['root'])
        results.append(dict(label=r['label'],parent=r['parent'],native_certificate=cert,parent_native_steps=len(parent['native_witness']),neighbor_a=len(a_s),neighbor_b=len(b_s),intersection=len(a_s&b_s)))
    (p/'symmetry_witness_audit.json').write_text(json.dumps(dict(rows=results,wall_seconds=time.monotonic()-t),separators=(',',':')))
if __name__=='__main__':main()
