"""Run all registered windows and replay circuits on every Boolean input."""
import gzip
import hashlib
import itertools
import json
import platform
import random
import subprocess
import time
from pathlib import Path

D = Path(__file__).resolve().parent
src = D.parent / 'alphacnot_deep_20261203/larger'
def load(p): return json.load(gzip.open(p))
def verify(gold,circuit):
    n=len(gold)
    for x in range(1<<n):
        bits=sum((((sum(b<<j for j,b in enumerate(row))&x).bit_count()&1)<<i) for i,row in enumerate(gold))
        for gate in circuit:
            bits ^= ((bits>>(gate//8))&1)<<(gate%8)
        assert bits==x,(x,circuit)

def main():
    started=time.monotonic()
    rows=[]; hashes={}
    for n in [8,7,6]:
        p=src/f'{n}-raw.json.gz'; pm=src/f'{n}-pmh_raw.json.gz'
        hashes.update({f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [p,pm]})
        d=load(p); classical=load(pm)
        gates=[8*a+b for a,b in itertools.permutations(range(n),2)]
        for i,gold in enumerate(d['gold']):
            learned=min((q for q in d['models']['mix']['greedy'][i][1:] if q['status']=='solved'), key=lambda q:q['length'])
            pmh=min(classical[i][1:],key=lambda q:q['length'])
            for k,seq in [('learned',[gates[a] for a in learned['sequence']]),('pmh',[8*c+t for c,t in pmh['sequence']])]:
                rows.append(dict(width=n,index=i,origin=k,gold=gold,base=seq))
    subprocess.run(['clang++','-O3','-std=c++17',str(D/'windows.cpp'),'-o','/tmp/consequence-windows'],check=True)
    inputs=''.join(' '.join(map(str,[r['width'],41719+idx,len(r['base']),*r['base']]))+'\n' for idx,r in enumerate(rows))
    p=subprocess.run(['/tmp/consequence-windows'],input=inputs,text=True,stdout=subprocess.PIPE,check=True)
    answers=list(map(json.loads,p.stdout.splitlines()))
    for j,r in enumerate(rows):
        verify(r['gold'],r['base'])
        for k,a in zip(['retime','contiguous','random'],answers[3*j:3*j+3]):
            verify(r['gold'],a['seq']);r[k]=a
    with gzip.GzipFile(D/'rows.json.gz','wb',mtime=0) as f:f.write(json.dumps(rows,separators=(',',':')).encode())
    out={}
    for n in (8,7,6):
        for b in ('learned','pmh'):
            grp=[r for r in rows if r['width']==n and r['origin']==b]
            out[f'{n}-{b}']={k:dict(total=sum(len(r['base'] if k=='base' else r[k]['seq']) for r in grp),
                wins_vs_retime=sum(len(r['base'] if k=='base' else r[k]['seq'])<len(r['retime']['seq']) for r in grp),
                losses_vs_retime=sum(len(r['base'] if k=='base' else r[k]['seq'])>len(r['retime']['seq']) for r in grp),
                probes=sum(r[k]['probes'] for r in grp) if k!='base' else 0,
                cpu_us=sum(r[k]['us'] for r in grp) if k!='base' else 0) for k in ('base','retime','contiguous','random')}
    (D/'summary.json').write_text(json.dumps(dict(cells=out,seconds=time.monotonic()-started,host=platform.machine(),sha256=hashes),indent=2)+'\n')
    print(out)
if __name__=='__main__':main()
