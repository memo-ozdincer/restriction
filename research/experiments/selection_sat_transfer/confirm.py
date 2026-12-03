"""Evaluate frozen full assignments under new continuation randomness."""
import gzip,json,os,subprocess,sys
from pathlib import Path
from audit import verifier,snapshot

here=Path(__file__).parent
base=Path('/tmp/rrl-selection-nlsat/panel.c').read_text()
src=base.replace("prediction ? ((rand()%100 > 90) ^ (prediction[i-1]-'0')) : rand()%2","prediction[i-1]-'0'").replace('lane<8','lane<64').replace('flip<32768','flip<1024')
dest=Path('/tmp/rrl-selection-nlsat/confirm.c');dest.write_text(src)
exe=dest.with_suffix('')
subprocess.run(['cc','-O3',str(dest),'-lm','-o',str(exe)],check=True)
bank=json.load(gzip.open(here/'records.json.gz'))['formulas']
found=[]
for key,r in bank.items():
    n=int(key);lanes=r['learned'];raw=[l['raw'] for l in lanes]
    ties=[j for j,val in enumerate(raw) if val==min(raw)]
    gains=[j for j,l in enumerate(lanes) if snapshot(l,1024)['best']==0]
    if not gains or any(j in gains for j in ties):continue
    choice=min(gains,key=lambda j:(snapshot(lanes[j],1024)['step'],j))
    path=next(Path(sys.argv[1]).rglob(f'uf250-0{n}.cnf'))
    check=verifier(path);seed=875000+100*n
    row=dict(formula=n,seed=seed,choice=choice,baseline=ties[0],raw=raw)
    for tag,j in [('selected',choice),('minimum',ties[0])]:
        full=lanes[j]['start']
        text=subprocess.check_output([str(exe),'-m1024',str(path),str(seed)],env={**os.environ,'LEARNED_SAT_BITS':full},text=True)
        points={}
        for l in text.splitlines():
            if l.startswith('PRE '):
                _,ix,v,s=l.split();assert s==full and int(v)==raw[j]
            elif l.startswith('POINT '):
                _,ix,step,end,best,since,witness,endpoint=l.split()
                if int(step)==1024 or int(best)==0:
                    assert check(witness)==int(best) and check(endpoint)==int(end)
                    points[int(ix)]=dict(step=int(step),best=int(best),witness=witness)
        assert len(points)==64;row[tag]=[points[i] for i in range(64)]
    found.append(row)
with gzip.open(here/'confirmation.json.gz','wt') as f:json.dump(found,f)
for row in found:
    print(row['formula'],row['raw'][row['choice']],row['raw'][row['baseline']],*[sum(p['best']==0 for p in row[tag]) for tag in ('selected','minimum')])
