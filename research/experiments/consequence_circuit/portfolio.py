"""Verify and charge every archived candidate before selecting the best circuit."""
import gzip
import itertools
import json
import subprocess
from pathlib import Path
from functools import reduce
from operator import xor

D=Path(__file__).resolve().parent
src=D.parent/'alphacnot_deep_20261203/larger'
gates=[8*c+t for c,t in itertools.permutations(range(8),2)]
def words():
    return [sum(((x>>k)&1)<<x for x in range(256)) for k in range(8)]
inputs=words()
def exact(gold,path):
    wires=[reduce(xor,(col for b,col in zip(row,inputs) if b),0) for row in gold]
    for a in path:wires[a%8]^=wires[a//8]
    assert wires==inputs
def main():
    data=json.load(gzip.open(src/'8-raw.json.gz'))
    rows=data['models']['mix']['greedy']
    candidates=[]; payload=[]
    for i,row in enumerate(rows):
        for k,r in enumerate(row[1:]):
            seq=[gates[a] for a in r['sequence']]
            if r['status']!='solved':
                candidates.append(dict(root=i,index=k,solved=False,seq=seq));continue
            rec=dict(root=i,index=k,solved=True,seq=seq)
            exact(data['gold'][i],seq)
            candidates.append(rec)
            payload.append(' '.join(map(str,[8,41817+50*i+k,len(seq),*seq])))
    proc=subprocess.run(['/tmp/consequence-windows'],input='\n'.join(payload)+'\n',text=True,capture_output=True,check=True)
    out=iter(proc.stdout.splitlines())
    for r in candidates:
        if not r['solved']:continue
        for arm in ('retime','contiguous','random'):
            x=json.loads(next(out));exact(data['gold'][r['root']],x['seq'])
            r[arm]={k:x[k] for k in ('probes','us','seq')}
    assert next(out,None) is None
    results=[]
    for K in [4,8,16,25,50]:
        for mode in ('original','retime','contiguous','random'):
            total=raw_winner_improved=rank_flips=calls=probes=time_us=0; picks=[]
            for i in range(100):
                root=candidates[50*i:50*i+K]
                calls+=sum(len(r['seq']) for r in root)
                feasible=[r for r in root if r['solved']]
                if mode!='original':
                    probes+=sum(r[mode]['probes'] for r in feasible)
                    time_us+=sum(r[mode]['us'] for r in feasible)
                raw=min(feasible,key=lambda r:len(r['seq']))
                key=lambda r:len(r['seq'] if mode=='original' else r[mode]['seq'])
                best=min(feasible,key=key);total+=key(best)
                rank_flips+=key(best)<key(raw)
                raw_winner_improved+=key(raw)<len(raw['seq'])
                picks.append([best['index'],key(best),raw['index'],len(raw['seq']),key(raw)])
            results.append(dict(K=K,method=mode,total=total,picks=picks,rank_flips=rank_flips,raw_winner_improved=raw_winner_improved,calls=calls,probes=probes,us=time_us))
    with gzip.GzipFile(D/'portfolio_rows.json.gz','wb',mtime=0) as f:f.write(json.dumps(candidates,separators=(',',':')).encode())
    (D/'portfolio.json').write_text(json.dumps(results,separators=(',',':'))+'\n')
    for r in results:print({k:v for k,v in r.items() if k!='picks'})
if __name__=='__main__':main()
