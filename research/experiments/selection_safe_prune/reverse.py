import gzip,json,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'consequence_circuit'))
from portfolio import exact
data=json.load(gzip.open(here.parent/'selection_native/native.json.gz'))
subprocess.run(['c++','-O3','-std=c++17',str(here/'search.cpp'),'-o','/tmp/rrl-safe-reverse'],check=True)
p=subprocess.Popen(['/tmp/rrl-safe-reverse'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
p.stdout.readline()
def compile(seq):
    p.stdin.write(' '.join(map(str,[0,len(seq),*seq]))+'\n');p.stdin.flush()
    return json.loads(p.stdout.readline())
out=[]
for r in data['records']:
    if r['method']!='optimized':continue
    seq=r['path'];elapsed=0;rounds=0
    while True:
        rev=compile(seq[::-1])
        fwd=compile(rev['seq'][::-1])
        elapsed+=rev['ns']+fwd['ns'];rounds+=1
        if '--repeat' not in sys.argv or seq==fwd['seq']:break
        assert len(fwd['seq'])<len(seq)
        seq=fwd['seq']
    exact(data['targets'][r['root']],fwd['seq'])
    out.append(dict(root=r['root'],index=r['index'],before=len(r['path']),seq=fwd['seq'],ns=elapsed,rounds=rounds))
p.stdin.close();assert p.wait()==0
print(sum(min(len(q['seq']) for q in out if q['root']==i) for i in range(100)), sum(q['ns'] for q in out)*1e-9)
with gzip.open(here/('reverse_repeat.json.gz' if '--repeat' in sys.argv else 'reverse.json.gz'),'wt') as dst:json.dump(out,dst,separators=(',',':'))
