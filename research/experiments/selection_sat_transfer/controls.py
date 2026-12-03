import gzip,json,os,re,subprocess,sys
from pathlib import Path
from audit import allocate,snapshot,verifier
here=Path(__file__).parent;bank=json.load(gzip.open(here/'records.json.gz'))['formulas']
dest=Path('/tmp/rrl-selection-nlsat/direct.c')
src=dest.with_name('panel.c').read_text();src=src.replace("prediction ? ((rand()%100 > 90) ^ (prediction[i-1]-'0')) : rand()%2","prediction ? ((void)rand(),prediction[i-1]-'0') : rand()%2").replace('flip<32768','flip<8192').replace('lane<8','lane<2')
dest.write_text(src);subprocess.run(['cc','-O3',str(dest),'-lm','-o',str(dest.with_suffix(''))],check=True)
untouched=dest.with_name('untouched');subprocess.run(['cc','-O3',sys.argv[2],'-lm','-o',str(untouched)],check=True)
out=[]
for key,r in bank.items():
    path=next(Path(sys.argv[1]).rglob(f'uf250-0{key}.cnf'));check=verifier(path)
    replay=subprocess.run([str(untouched),'-t1','-m8192',str(path),str(r['seed'])],text=True,capture_output=True)
    original=snapshot(r['uniform'][0],8192)
    assert (replay.returncode==10)==(original['best']==0)
    matched=re.search(r'numFlips\s*:\s*(\d+)',replay.stdout)
    assert matched and int(matched.group(1))==original['step']
    blob=subprocess.check_output([str(dest.with_suffix('')),'-m8192',str(path),str(r['seed'])],env={**os.environ,'LEARNED_SAT_BITS':r['bits']},text=True)
    lanes=[]
    for line in blob.splitlines():
        if line.startswith('PRE '):
            _,_,cost,bits=line.split();assert bits==r['bits'] and check(bits)==int(cost)
            lanes.append(dict(raw=int(cost),points=[]))
        elif line.startswith('POINT '):
            _,idx,step,e,b,_,wit,end=line.split()
            assert check(wit)==int(b) and check(end)==int(e)
            lanes[int(idx)]['points'].append(dict(step=int(step),end=int(e),best=int(b),witness=wit))
    one=snapshot(lanes[0],8192);two=[snapshot(l,4096) for l in lanes]
    row=dict(formula=int(key),one=one,both=two,ordinary_steps=int(matched.group(1)),
             first_two_perturbed=allocate(r['learned'],8192,2,False))
    out.append(row)
with gzip.open(here/'controls.json.gz','wt') as f:json.dump(out,f)
print('unperturbed direct',sum(r['one']['best']==0 for r in out),'two',sum(min(p['best'] for p in r['both'])==0 for r in out),
      'first two perturbed',sum(r['first_two_perturbed'][0]==0 for r in out))
