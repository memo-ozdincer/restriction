import argparse, gzip,json,math,statistics as st
from pathlib import Path
H=Path(__file__).resolve().parent;E=H.parent
def load(p):return json.load(gzip.open(p,'rt') if p.suffix=='.gz' else p.open())
def pair(a,b):return {'shorter/tied/longer':[sum(x<y for x,y in zip(a,b)),sum(x==y for x,y in zip(a,b)),sum(x>y for x,y in zip(a,b))],'mean_delta':st.mean(x-y for x,y in zip(a,b))}
def aggregate(rows,rule,nroots):
    lens=[];times=[];attempts=0;compiles=0;fails=0;pools=[];inv=0;gaps=[]
    for row in rows:
        d=row['default'];f=row['frames']
        if rule=='direct': pool=[d];comp=[]
        elif rule=='direct_compiled':pool=[d];comp=[d]
        else:
            k=8 if rule.startswith('first8') else 50
            pool=f[:k];v=[i for i,x in enumerate(pool) if 'best' in x];v.sort(key=lambda i:(len(pool[i]['best']['seq']),i))
            if rule.endswith('_raw'):comp=[]
            elif rule.endswith('_winner'):comp=[pool[v[0]]] if v else []
            elif rule.endswith('_top8'):comp=[pool[i] for i in v[:8]]
            elif rule.endswith('_all'):comp=[pool[i] for i in v]
            else:raise AssertionError(rule)
        v=[p for p in pool if 'best' in p]
        fails+=len(pool)-len(v)
        attempts+=sum(p.get('actual_internal_attempts',p.get('configs',1)) for p in pool)
        compiles+=len(comp);times.append(sum(p['seconds'] for p in pool)+sum(x['compile_seconds'] for x in comp))
        if not v:
            lens.append(None);continue
        if comp:
            lens.append(min(len(x['compiled']) for x in comp))
            if len(comp)==len(v):
                best_raw=min(len(x['best']['seq']) for x in v)
                best_of_ties=min(len(x['compiled']) for x in v if len(x['best']['seq'])==best_raw)
                inv+=int(lens[-1]<best_of_ties);gaps.append(best_of_ties-lens[-1])
        else: lens.append(min(len(x['best']['seq']) for x in v))
    assert len(lens)==nroots
    return dict(mean=st.mean(v for v in lens if v is not None),costs=lens,coverage=sum(v is not None for v in lens),total_synth_calls=attempts,total_compile_calls=compiles,failed_frames=fails,total_logged_seconds=sum(times),strict_inversions_all_raw_ties=inv if gaps else None,gain_beyond_all_raw_ties=st.mean(gaps) if gaps else None)
def main():
    conf=load(E/'consequence_circuit/confirm.json')
    screen=load(E/'selection_scale/screen.json.gz')
    controls=load(E/'selection_scale/controls.json.gz')
    ref={'GL8_locked':{'neural8':[len(s) for s in conf['arms']['8']['sols']],'neural50raw':[len(s) for s in conf['arms']['50']['sols']]}}
    for s,c in zip(screen,controls):ref[f"CNOTRL{s['n']}"]={'neural8':[r['win'] for r in s['arms']['outer8']['rows']],'neural50raw':[r['win'] for r in s['arms']['raw50']['rows']],'neural50top8':[r['top8'] for r in c['strong50']['rows']]}
    rules=['direct','direct_compiled','first8_raw','first8_winner','first8_all','first50_raw','first50_winner','first50_top8','first50_all']
    out=dict(references={p:{k:{'mean':st.mean(v),'costs':v} for k,v in r.items()} for p,r in ref.items()},methods={})
    for p in sorted(H.glob('*_compiled.json.gz')):
        d=load(p);out['methods'][d['method']]=a={}
        for b in d['panels']:
            q=a[b['name']]={k:aggregate(b['rows'],k,len(b['rows'])) for k in rules}
            for k,v in q.items():
                if v['coverage']==len(b['rows']):v['paired_neural8']=pair(v['costs'],ref[b['name']]['neural8'])
            print(d['method'],b['name'],'raw/compiled 8,50',[round(q[k]['mean'],3) for k in ['first8_raw','first8_all','first50_raw','first50_top8','first50_all']], 'seconds8/50',[round(q[k]['total_logged_seconds'],3) for k in ['first8_all','first50_top8','first50_all']], 'strict inversion8/50',[q[k]['strict_inversions_all_raw_ties'] for k in ['first8_all','first50_all']])
        a['setup']={k:d[k] for k in ['import_seconds','warmup_seconds','compiler_build_seconds','compiler_startup_seconds','versions']}
    (H/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
