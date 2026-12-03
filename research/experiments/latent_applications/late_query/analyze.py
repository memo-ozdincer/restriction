from collections import Counter, defaultdict
from pathlib import Path
import gzip
import json
import re

HERE=Path(__file__).resolve().parent
def summarize(data):
    rows=data['rows']
    pairs=defaultdict(list)
    for row in rows:
        pairs[row['arm'],row['case'],row['render'],row['var'],row['add']].append(row)
    assert len(rows)==1152 and all(len(p)==2 for p in pairs.values())
    out={}
    for arm in ['source','note','both','oracle']:
        panel=[r for r in rows if r['arm']==arm]
        suites=defaultdict(list)
        for r in panel:
            suites[r['case'],r['render'],r['version']].append(r)
        result={'slot_correct':sum(r['correct'] for r in panel),'slots':len(panel),
                'suite_correct':sum(all(r['correct'] for r in s) for s in suites.values()),'suites':len(suites)}
        for add in [0,1]:
            for ch in [True,False]:
                selected=[s for (v,*_),s in pairs.items() if v==arm and s[0]['add']==add and s[0]['changed']==ch]
                result[f'{"plus1" if add else "direct"}_{"changed" if ch else "preserved"}']={
                    'both_correct':sum(all(r['correct'] for r in s) for s in selected),'pairs':len(selected)}
        out[arm]=result
    notes=data['notes']
    parse=lambda text: bool(re.fullmatch(r'[0-9] [0-9] [0-9]',text))
    out['generated_notes']={'total':len(notes),'format':sum(parse(n['text']) for n in notes),
                            'exact':sum(n['text']==n['oracle'] for n in notes)}
    out['gained_lost']={}
    for a,b in [('source','note'),('source','both'),('source','oracle')]:
        counts=Counter()
        for (arm,*key),s in pairs.items():
            if arm!=a:continue
            p=pairs[b,*key]
            outcome=('1' if all(r['correct'] for r in s) else '0')+('1' if all(r['correct'] for r in p) else '0')
            counts[outcome]+=1
        out['gained_lost'][a+'_'+b]=dict(counts)
    out['cache_audit']={'top_matches':sum(s['top_match'] for s in data['checks']),
                        'n':len(data['checks']),'max_digit_logit_delta':max(s['digit_max_error'] for s in data['checks']),
                        'canonical_slot_count':sum(r['canonical'] for r in rows)}
    return out
if __name__=='__main__':
    result=summarize(json.load(gzip.open(HERE/'raw.json.gz')))
    (HERE/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
