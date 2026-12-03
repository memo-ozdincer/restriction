from collections import defaultdict
import json
from pathlib import Path
import statistics

here=Path(__file__).resolve().parent
def summarize(rows):
    out={}
    for ck in sorted({r['ck'] for r in rows}):
        bins={}
        for vis in ('full','sealed','blind'):
            for new in (False,True):
                sub=[r for r in rows if r['ck']==ck and r['vis']==vis and (r['add']==2)==new]
                bycase=defaultdict(list)
                for r in sub:
                    bycase[r['id']].append(r['D'])
                mean_family=[statistics.mean(ds) for ds in bycase.values()]
                bins[vis+('_new' if new else '_native')]=dict(n=len(sub),pos=sum(r['D']>0 for r in sub),
                    tie=sum(r['D']==0 for r in sub),median_D=statistics.median(r['D'] for r in sub),
                    families_positive=sum(m>0 for m in mean_family),n_families=len(mean_family),
                    both_forced=sum(r['logits'][0][0]>r['logits'][0][1] and
                                    r['logits'][1][1]>r['logits'][1][0] for r in sub))
        out[ck]=bins
    return out
if __name__=='__main__':
    result=summarize(json.loads((here/'raw.json').read_text()))
    (here/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    for k,v in result.items():print(k,v['sealed_native'],v['sealed_new'])
