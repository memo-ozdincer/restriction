"""Recompute reported costs, verify all reported physical circuits and summarize."""
import gzip
import json
from pathlib import Path
from statistics import mean

HERE=Path(__file__).resolve().parent

def verify(mat,path,n):
    # Columns represented by their output bit-mask. Adjacent CNOTs update the
    # selected output bit in each column. This does not use the construction helpers.
    columns=[sum(int(mat[i][j])<<i for i in range(n)) for j in range(n)]
    for gate in path:
        c,t=divmod(gate,n)
        columns=[x ^ (((x>>c)&1)<<t) for x in columns]
    assert columns==[1<<j for j in range(n)]

def main():
    saved={}
    constructions={}
    for file in ['screen','dense']:
        bank=json.load(gzip.open(HERE/(file+'.json.gz')))
        control=json.load(gzip.open(HERE/('controls.json.gz' if file=='screen' else 'dense_controls.json.gz')))
        audit=[]
        for panel,cs in zip(bank,control):
            n=panel['n'];rows=panel['roots']
            certs=0
            for arm,b in panel['arms'].items():
                if arm=='raw50':
                    assert b['calls']==sum(v['calls'] for r in b['rows'] for v in r['rows'])
                for info,trials in zip(rows,b['rows']):
                    for v in trials['rows']:
                        if 'raw' in v:
                            verify(info['matrix'],v['raw'],n);certs+=1
                        if 'compiled' in v:
                            verify(info['matrix'],v['compiled'],n);certs+=1
            for r,pc in zip(rows,cs['strong50']['rows']):
                for p in pc['processed'].values():verify(r['matrix'],p,n);certs+=1
            for name in ['pmh8','pmh16']:
                for r,pc in zip(rows,cs[name]['rows']):
                    for a in pc['rows']:verify(r['matrix'],a['seq'],n);certs+=1
            for group in ['all',*sorted({r['name'] for r in rows})]:
                ix=[i for i,r in enumerate(rows) if group=='all' or r['name']==group]
                series={a:[b['rows'][i]['win'] for i in ix] for a,b in panel['arms'].items()}
                for method in ['first8','outer8','proxy8']:
                    judge=[panel['arms'][method]['rows'][i]['rows'] for i in ix]
                    series[method+'_finalist']=[len(min((v for v in cand if 'raw' in v),key=lambda r:len(r['raw']))['compiled']) for cand in judge]
                series['top8of50']=[cs['strong50']['rows'][i]['top8'] for i in ix]
                series['tiesof50']=[cs['strong50']['rows'][i]['tie'] for i in ix]
                for name in ['pmh8','pmh16']:series[name]=[cs[name]['rows'][i]['win'] for i in ix]
                stats={'n':n,'class':group,'N':len(ix),'means':{k:mean(v) for k,v in series.items()},'paired':{}}
                for ref in ('first8','raw50','top8of50','pmh8','pmh16'):
                    ds=[x-y for x,y in zip(series['outer8'],series[ref])]
                    stats['paired'][ref]=[sum(((d>0)-(d<0))==x for d in ds) for x in [-1,0,1]]
                if group=='all':
                    stats['replayed_paths']=certs
                    stats['wall']={a:b['seconds'] for a,b in panel['arms'].items()}
                    stats['calls']={a:b['calls'] for a,b in panel['arms'].items()}
                    stats['pmh_wall']={a:b['seconds'] for a,b in cs.items() if 'seconds' in b}
                audit.append(stats)
        saved[file]=audit
    (HERE/'screen_summary.json').write_text(json.dumps(saved,indent=1)+'\n')
if __name__=='__main__': main()
