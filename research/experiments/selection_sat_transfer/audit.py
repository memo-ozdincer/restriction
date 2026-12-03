"""Independent replay scoring from raw DIMACS without TensorFlow or native solver code."""
import gzip,json,sys
from pathlib import Path
from statistics import mean

here=Path(__file__).parent
def verifier(path):
    rows=[]
    for l in path.read_text().splitlines():
        l=l.strip()
        if l.startswith('%'):break
        if l and l[0] not in 'cp':rows.append(list(map(int,l.split()))[:-1])
    bits=[[0,0,0] for _ in range(250)];neg=[0]*3
    for i,row in enumerate(rows):
        for j,l in enumerate(row):
            bits[abs(l)-1][j]|=1<<i
            if l<0:neg[j]|=1<<i
    def score(s):
        assert len(s)==250 and set(s)<=set('01')
        p=neg.copy()
        for v,b in enumerate(s):
            if b=='1':
                for j in range(3):p[j]^=bits[v][j]
        return len(rows)-(p[0]|p[1]|p[2]).bit_count()
    return score

def snapshot(lane,limit):
    points=lane['points']
    if lane['raw']==0:return dict(best=0,step=0,end=0)
    cut=next((p for p in points if p['step']==limit or (p['best']==0 and p['step']<=limit)),None)
    assert cut is not None
    return cut

def allocate(lanes,limit,count,rank):
    order=sorted(range(8),key=lambda j:(lanes[j]['raw'],j)) if rank else list(range(8))
    cost=0;best=min(l['raw'] for l in lanes) if rank or count>1 else lanes[0]['raw']
    for j in order[:count]:
        if best==0:break
        p=snapshot(lanes[j],limit//count)
        best=min(best,p['best']);cost+=p['step']
    assert cost<=limit
    return best,cost

def main():
    bank=json.load(gzip.open(here/'records.json.gz')); panels={}
    for source in ['learned','uniform']:
        records=[]
        for n,r in bank['formulas'].items():
            check=verifier(next(Path(sys.argv[1]).rglob(f'uf250-0{n}.cnf')))
            assert check(r['cdcl'])==0
            lanes=r[source]
            for l in lanes:
                assert l['raw']==check(l['start'])
                for p in l['points']:
                    assert p['end']==check(p['endpoint']) and p['best']==check(p['witness'])
            raw=[l['raw'] for l in lanes]
            row=dict(n=int(n),raw=raw,model=check(r['bits']),cdcl_seconds=r['cdcl_seconds'])
            for limit in [2048,8192,32768]:
                arms={}
                for k in [1,2,4,8]:
                    arms['top'+str(k)]=allocate(lanes,limit,k,True)
                arms['first']=allocate(lanes,limit,1,False)
                vals=[snapshot(l,limit//8)['best'] for l in lanes]
                ties=[j for j,v in enumerate(raw) if v==min(raw)]
                arms['equal_short_raw_winner']=allocate(lanes,limit//8,1,True)
                row[limit]=dict(arms=arms,short_values=vals,inversion=min(vals)<min(vals[j] for j in ties),
                                solution_requires_longer=min(vals)==0 and min(vals[j] for j in ties)>0)
            records.append(row)
        summ={}
        for lim in [2048,8192,32768]:
            agg={}
            for method in records[0][lim]['arms']:
                answers=[r[lim]['arms'][method] for r in records]
                agg[method]=dict(solved=sum(v[0]==0 for v in answers),mean_unsat=mean(v[0] for v in answers),actual_flips=sum(v[1] for v in answers))
            top8=[r[lim]['arms']['top8'][0]==0 for r in records]
            top1=[r[lim]['arms']['top1'][0]==0 for r in records]
            summ[lim]=dict(methods=agg,inversions=sum(r[lim]['inversion'] for r in records),hidden_solutions=sum(r[lim]['solution_requires_longer'] for r in records),
                           only_8=sum(a and not b for a,b in zip(top8,top1)),only_1=sum(b and not a for a,b in zip(top8,top1)))
        panels[source]=dict(summary=summ,rows=records)
    (here/'audit.json').write_text(json.dumps(panels,indent=1)+'\n')
    for k,s in panels.items():
        print(k)
        for lim,row in s['summary'].items():
            print(lim,[(m,v['solved'],round(v['mean_unsat'],3)) for m,v in row['methods'].items()],row['inversions'],row['hidden_solutions'],row['only_8'],row['only_1'])
if __name__=='__main__':main()
