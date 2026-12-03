from pathlib import Path
import json
from collections import defaultdict

here=Path(__file__).resolve().parent
def summarize(r):
    groups=defaultdict(list)
    for x in r:
        changed=x['gold'][0]!=x['gold'][1]
        groups['changed' if changed else 'unchanged'].append(x)
        if changed:
            groups['init' if x['initial'] else 'write'].append(x)
            groups['last_literal_changes' if x['last'][0]!=x['last'][1] else 'earlier_literal_changes'].append(x)
            if not x['initial']:
                groups['last_write_site' if x['last'][0]!=x['last'][1] else 'earlier_write_site'].append(x)
    out={}
    for name,rows in groups.items():
        out[name]={'n':len(rows)}
        for k in ['base','sealed192','abrupt','sealed384','blind384','ordinary','last']:
            out[name][k]=sum(list(map(str,x[k]))==list(map(str,x['gold'])) for x in rows)
    return out

if __name__=='__main__':
    rows=json.loads((here/'raw.json').read_text())
    result=summarize(rows)
    (here/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    for k,v in result.items():print(k,v)
