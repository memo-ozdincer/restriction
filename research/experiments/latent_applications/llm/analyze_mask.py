"""Reproduce the paired full-vocabulary and raw-error counts for the late mask."""
import gzip
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
with gzip.open(HERE/'output.json.gz','rt') as f:
    pure=json.load(f)['results']
with gzip.open(HERE/'masked.json.gz','rt') as f:
    masked=json.load(f)['results']
out={}
for live in (True,False):
    arms={}
    for arm in masked[0]['arms']:
        directions=[]
        by_pair=[]
        for p,m in zip(pure,masked):
            assert p['index']==m['index']
            if p['pair']['live']!=live:
                continue
            cases=p['pair']['cases']
            pair=[]
            for i,z in enumerate(m['arms'][arm]['scores']):
                a,b=cases[i]['expected'],cases[1-i]['expected']
                row=dict(correct=z['whole_rank']==1,rank=z['whole_rank'],
                         donor=z['top_id']==p['passes'][-1][1-i]['correct_id'],
                         prefer_own=z['digit_logits'][a]>z['digit_logits'][b],
                         fallback=z['whole_rank']!=1 and z['top_token']==str(p['pair']['addition']))
                directions.append(row)
                pair.append(row['correct'])
            by_pair.append(sum(pair))
        arms[arm]=dict(directions=len(directions),correct=sum(x['correct'] for x in directions),
                       donor=sum(x['donor'] for x in directions),prefer_own=sum(x['prefer_own'] for x in directions),
                       worst_rank=max(x['rank'] for x in directions),errors_outputting_addend=sum(x['fallback'] for x in directions),
                       pairs_with_both_correct=by_pair.count(2),pairs_with_neither_correct=by_pair.count(0))
    out['live' if live else 'overwritten']=arms
(HERE/'mask_summary.json').write_text(json.dumps(out,indent=2)+'\n')
