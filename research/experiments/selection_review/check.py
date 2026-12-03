import gzip,json
from pathlib import Path
from collections import Counter
from statistics import mean
h=Path(__file__).resolve().parent
def load(d,f):return json.load(gzip.open(h.parent/d/(f+'.json.gz')))
s='selection_scale'
res={}
def verify(mat,seq):
    n=len(mat);rows=[1<<i for i in range(n)]
    for gate in reversed(seq):
        c,t=divmod(gate,n);assert 0<=t<n and 0<=c<n and t!=c
        rows[t]^=rows[c]
    assert rows==[sum(v<<j for j,v in enumerate(r)) for r in mat]
seen=set()
for p,c in [('screen','controls'),('dense','dense_controls')]:
    bank=load(s,p);control=load(s,c);lens=[0,0];counts=[0,0];fails=[0,0];wdl=Counter();wins=[];times=[0.,0.];roots=0
    for b,v in zip(bank,control):
        A,B=(b['arms'][key] for key in ('outer8','raw50'))
        times=[l+r['seconds'] for l,r in zip(times,[A,B])]
        for root,z8,z50,extra in zip(b['roots'],A['rows'],B['rows'],v['strong50']['rows']):
            m=root['matrix'];key=tuple(tuple(row) for row in m);assert key not in seen;seen.add(key);roots+=1
            for k,rr in enumerate([z8,z50]):
                counts[k]+=sum(r['calls'] for r in rr['rows']);fails[k]+=sum(r['status']!='solved' for r in rr['rows'])
            assert [x['index'] for x in z8['rows']]==[x['index'] for x in sorted(z50['rows'],key=lambda x:(x['prescore'],x['index']))[:8]]
            for x in z8['rows']:
                y=z50['rows'][x['index']];assert x.get('raw')==y.get('raw')
            strong=sorted((x for x in z50['rows'] if x.get('raw') is not None),key=lambda x:(len(x['raw']),x['index']))[:8]
            best=min((extra['processed'][str(x['index'])] for x in strong),key=len)
            robust=min((x['compiled'] for x in z8['rows'] if 'compiled' in x),key=len)
            for seq in [best,robust]:verify(m,seq)
            lens[0]+=len(robust);lens[1]+=len(best)
            wdl[(len(robust)>len(best))-(len(robust)<len(best))]+=1
    res[p]=dict(roots=roots,means=[i/roots for i in lens],calls=counts,failed_drafts=fails,wdl=dict(wdl),seconds_screen8_and_raw50=times)
d=load('selection_native','native');ties={a:0 for a in ['raw','post']};changes=Counter()
for i in range(len(d['targets'])):
    pool=[r for r in d['records'] if r['root']==i and r['method']=='optimized']
    raw={r['index']:r for r in d['records'] if r['root']==i and r['method']=='raw'}
    L=lambda r:len(r['assembly'])
    for mode in ties:
        C=(lambda r:r['raw']) if mode=='raw' else (lambda r:len(r['path']))
        lim=min(map(C,pool)); ties[mode]+=min(L(r) for r in pool if C(r)==lim)>min(map(L,pool))
    for r in pool:
        u=raw[r['index']]
        if len(r['path'])<len(u['path']):
            changes[(L(r)>L(u))-(L(r)<L(u))]+=1
res['native']={'strict_all_ties':ties,'changes':dict(changes)}
print(res)
(h/'audit.json').write_text(json.dumps(res,indent=2)+'\n')
