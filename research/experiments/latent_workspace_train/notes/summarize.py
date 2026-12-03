"""Report matched held-out answers and measured serial prefix-reuse cost."""
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
from statistics import mean, median

P=Path(__file__).resolve().parent
def summarize(data):
    rows=data['rows']
    note_map={(n['case'],n['version']):n for n in data['notes']}
    out={}
    pairs=defaultdict(list)
    for row in rows:
        pairs[row['arm'],row['case'],row['var'],row['add']].append(row)
    for arm in ('source','note','oracle'):
        a={}
        for kset, adds in [('native',(0,1)),('heldout',(2,)),('direct',(0,)),('plus1',(1,))]:
            select=[r for r in rows if r['arm']==arm and r['add'] in adds]
            grouped=defaultdict(list)
            for row in select:
                grouped[row['case'],row['version']].append(row['correct'])
            part=dict(correct=sum(r['correct'] for r in select),count=len(select),
                      suites_correct=sum(all(v) for v in grouped.values()),suites=len(grouped))
            for ch in (True,False):
                selected=[p for (ar,*_),p in pairs.items()
                          if ar==arm and p[0]['add'] in adds and p[0]['changed']==ch]
                part['changed' if ch else 'preserved']=dict(
                    both=sum(all(r['correct'] for r in p) for p in selected),n=len(selected),
                    same_prediction=sum(p[0]['top_id']==p[1]['top_id'] for p in selected))
            a[kset]=part
        costs=[r for r in data['costs'] if r['arm']==arm]
        a['costs']={'mean_retained_kv_B':mean(r['cache']['bytes'] for r in costs),
                    'mean_preparation_tokens':mean(r['total_preparation_tokens'] for r in costs),
                    'mean_preparation_ms':mean(r['total_preparation_ms'] for r in costs),
                    'mean_cache_tokens':mean(r['cache']['tokens'] for r in costs),
                    'fanout':{}}
        for n in (1,2,4,6):
            budgets=[r['budgets'][str(n)] for r in costs]
            a['costs']['fanout'][n]=dict(
                mean_ms=mean(v['ms'] for v in budgets),median_ms=median(v['ms'] for v in budgets),
                mean_block_tokens=mean(v['block_tokens'] for v in budgets),
                mean_tokens=mean(v['tokens'] for v in budgets))
        out[arm]=a
    notes=data['notes']
    out['notes']={'perfect':sum(n['text']==n['oracle'] for n in notes),'n':len(notes),
                  'well_formed':sum(len(n['text'].split())==3 and all(v.isdigit() for v in n['text'].split()) for n in notes)}
    def follows(row):
        n=note_map[row['case'],row['version']]['text'].split()
        if len(n)!=3 or not all(v.isdigit() for v in n):
            return False
        return row['top']==str(int(n[row['var']])+row['add'])
    out['follows_note']={k:dict(matches=sum(follows(r) for r in rows if r['arm']=='note' and r['add'] in adds),
                                 total=sum(r['arm']=='note' and r['add'] in adds for r in rows))
                         for k,adds in [('native',(0,1)),('heldout',(2,))]}
    out['parity']=dict(matched=sum(c['top_match'] for c in data['replay']),total=len(data['replay']),
                       max_digit_delta=max(c['digit_max_delta'] for c in data['replay']))
    return out

if __name__=='__main__':
    outfile=P/'summary.json'
    data=json.load(gzip.open(P/'raw.json.gz'))
    assert len(data['rows'])==26*2*9*3
    outfile.write_text(json.dumps(summarize(data),indent=2)+'\n')
