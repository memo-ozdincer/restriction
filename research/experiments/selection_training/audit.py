"""Independent integer-row replay of every sampled CNOT circuit and terminal score."""
import gzip
import json
from collections import Counter
from pathlib import Path
D=Path(__file__).resolve().parent

def closes(matrix,seq):
    rows=[sum(v<<j for j,v in enumerate(row)) for row in matrix]
    for gate in seq:
        c,t=divmod(gate,8)
        assert c!=t and 0<=c<8
        rows[t]^=rows[c]
    return rows==[1<<i for i in range(8)]

def main():
    seen=set();out={}
    for fname in ('train.json.gz','test.json.gz','probe_paths.json.gz'):
        b=json.load(gzip.open(D/fname))
        ids={tuple(tuple(xs) for xs in m) for m in b['matrices']}
        assert len(ids)==len(b['matrices']) and not ids&seen
        seen.update(ids)
        ctr=Counter();witness=None
        for m,rr in zip(b['matrices'],b['rows']):
            ctr['roots']+=1
            raw_best=min([len(r['raw']) for r in rr if r['solved']],default=100)
            optimized_best=min([len(r['optimized']) for r in rr if r['solved']],default=100)
            if not any(len(r['raw'])==raw_best and len(r['optimized'])==optimized_best for r in rr if r['solved']) and optimized_best<100:
                ctr['strict_raw_compiled_reversal']+=1
                excess=min(len(r['raw']) for r in rr if r['solved'] and len(r['optimized'])==optimized_best)-raw_best
                if witness is None or excess>witness['excess']:witness=dict(matrix=m,branches=rr,excess=excess)
            ctr['distinct_compiled_sequences']+=len({tuple(r['optimized']) for r in rr if r['solved']})
            for r in rr:
                ctr['paths']+=1
                assert closes(m,r['raw'])==r['solved']
                if r['solved']:
                    assert closes(m,r['optimized'])
                    ctr['valid']+=1
                else:assert not r['optimized']
                if len(rr)>1 and r['rank'] and r['raw'][:2]==[r['raw'][0]]*2:
                    ctr['immediate_undo']+=1
                    ctr['same_native_tail']+=r['raw'][2:]==rr[0]['raw']
                    ctr['undo_compiled_strict_win']+=int(r['solved'] and (not rr[0]['solved'] or len(r['optimized'])<len(rr[0]['optimized'])))
        fallback=None
        if fname!='train.json.gz':
            gates=calls=solved=0
            for rr in b['rows']:
                selected=rr[0] if rr[0]['solved'] else rr[1]
                calls+=len(rr[0]['raw'])+(len(rr[1]['raw'])-1 if selected is rr[1] else 0)
                gates+=len(selected['optimized']) if selected['solved'] else 100
                solved+=selected['solved']
            fallback=dict(compiled=gates/len(b['rows']),calls=calls,solved=solved)
        out[fname]=dict(counts=dict(ctr),witness=witness,fallback=fallback)
    (D/'audit.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':main()
