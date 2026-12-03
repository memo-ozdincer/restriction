import subprocess,json,itertools,time
from pathlib import Path
p=Path(__file__).resolve().parent
source=json.loads((p/'shorten_panel.json').read_text());results=[]
for row in source['rows']:
    if 'words' not in row:continue
    code=row['words'];n,w,d=(row[k] for k in ('n','w','d'))
    def verify(ws,width):
        assert all(v.bit_count()==w and v.bit_length()<=width for v in ws)
        assert all((u^v).bit_count()>=d for u,v in itertools.combinations(ws,2))
    verify(code,n)
    t=time.monotonic()
    lines=subprocess.check_output(['/tmp/rrl-code-shorten',*map(str,(n,w,d))],input=' '.join(map(str,code)).encode()).decode().splitlines()
    elapsed=time.monotonic()-t
    end=list(map(int,lines[-1].split()[1:]));verify(end,n)
    steps=[list(map(int,l.split()[1:])) for l in lines[:-1]]
    index=min(range(n),key=lambda i:sum(1 for x in end if x>>i&1))
    shortened=[((x>>(index+1))<<index)|(x&((1<<index)-1)) for x in end if not x>>index&1];verify(shortened,n-1)
    results.append(dict(parameters=[n,w,d],parent=len(code),target=row['target'],baseline=len(code)-steps[0][0],result=len(shortened),index=index,steps=steps,seconds=elapsed,witness=shortened if len(shortened)>row['target'] else None))
(p/'shorten.json').write_text(json.dumps(results))
print([(r['parameters'],r['baseline'],r['result'],r['target']) for r in results])
