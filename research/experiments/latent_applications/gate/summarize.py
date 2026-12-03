import json
from collections import defaultdict
from pathlib import Path

def summarize(rows):
    summary={}
    for arm in ['program','registers']:
        panel=[r for r in rows if r['arm']==arm]
        pairs=defaultdict(list)
        sets=defaultdict(list)
        for r in panel:
            pairs[r['case'],r['render'],r['query']].append(r)
            sets[r['case'],r['render'],r['version']].append(r)
        assert len(panel)==768 and all(len(p)==2 for p in pairs.values())
        summary[arm]={'correct':sum(r['correct'] for r in panel),
                      'numeric_correct':sum(r['digit']==r['answer'] for r in panel),
                      'full_suites':sum(all(r['correct'] for r in p) for p in sets.values())}
        for changed in (True,False):
            selected=[p for p in pairs.values() if p[0]['changed']==changed]
            summary[arm]['changed' if changed else 'preserved']=dict(
                pairs=len(selected),both=sum(all(r['correct'] for r in p) for p in selected),
                same_output=sum(p[0]['top']==p[1]['top'] for p in selected))
    return summary

if __name__=='__main__':
    result=summarize(json.loads(Path(__file__).with_name('raw.json').read_text())['rows'])
    print(json.dumps(result,indent=2))
