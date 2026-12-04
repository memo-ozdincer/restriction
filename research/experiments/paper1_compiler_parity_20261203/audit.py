"""Independent forward replay of all stored outputs (paths saved as reductions)."""
import gzip,json,functools,operator,hashlib,statistics
from pathlib import Path
H=Path(__file__).resolve().parent
def load(p):return json.load(gzip.open(p,'rt'))
def audit(mat,path):
    n=len(mat)
    if n==8:
        # Each wire is a packed 256-bit truth table, not a basis-vector proof.
        wires=[sum(((x>>i)&1)<<x for x in range(256)) for i in range(n)]
    else:
        wires=[1<<i for i in range(n)]
    expected=[functools.reduce(operator.xor,(w for bit,w in zip(row,wires) if bit),0) for row in mat]
    for a in path[::-1]:
        c,t=divmod(a,n);assert c!=t and 0<=c<n and 0<=t<n;wires[t]^=wires[c]
    assert wires==expected
def main():
    d={};tot=0
    for p in sorted(H.glob('*_compiled.json.gz')):
        x=load(p);rec=dict(raw=0,compiled=0,failed=0,internal_attempts=0)
        for b in x['panels']:
            for r in b['rows']:
                for c in [r['default'],*r['frames']]:
                    if 'error' in c:rec['failed']+=1;continue
                    rec['internal_attempts']+=c.get('actual_internal_attempts',c['configs'])
                    for k,path in [('raw',c['best']['seq']),('compiled',c['compiled'])]:
                        audit(r['root']['matrix'],path);rec[k]+=1;tot+=1
                    assert len(c['compiled'])<=len(c['best']['seq'])
        d[x['method']]=rec
    print(d);print('total independent path replays',tot)
    # Verify live projected winners correspond exactly to original archived neural panel winner length and calls.
    live=load(H/'live.json.gz');ls=[]
    conf=json.load(open(H.parent/'consequence_circuit/confirm.json'));screen=load(H.parent/'selection_scale/screen.json.gz')
    roots=[conf['gold']]+[[r['matrix'] for r in b['roots']] for b in screen]
    expected=[conf['arms']['8']['sols']]+[[None for r in b['roots']] for b in screen]
    for pi,(p,ms,exp) in enumerate(zip(live['panels'],roots,expected)):
        r=p['runs'];n=3*2;assert len(r)==n
        for rr in r:
            for mat,seq in zip(ms,rr['winners']):audit(mat,seq)
            ls.append(dict(panel=p['name'],method=rr['method'],rep=rr['rep'],n=len(ms),sha256=hashlib.sha256(json.dumps(rr['winners']).encode()).hexdigest()))
            if rr['method']=='neural8':
                if pi==0:
                    assert [len(g) for g in rr['winners']]==list(map(len,exp));assert rr['model_calls']==conf['arms']['8']['logical']
                else:
                    ref=screen[pi-1]['arms']['outer8'];assert [len(g) for g in rr['winners']]==[q['win'] for q in ref['rows']];assert rr['model_calls']==ref['calls']
    (H/'audit.json').write_text(json.dumps(dict(methods=d,total_independent_paths=tot,live_winners=sum(r['n'] for r in ls),live=ls),indent=2)+'\n')
if __name__=='__main__':main()
