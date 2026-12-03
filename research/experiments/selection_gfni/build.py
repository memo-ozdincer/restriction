from pathlib import Path
import gzip
import json
import hashlib
import sys
import shutil

here=Path(__file__).resolve().parent
prev=here.parent/'selection_native'
review=here.parent/'selection_review'
def read(p):
    return json.load(gzip.open(p))
def build(out):
    out.mkdir(parents=True,exist_ok=True)
    d=read(prev/'native.json.gz')
    bp=read(review/'bp-amd.json.gz')
    targets=d['targets']+[[[int(a==b) for b in range(8)] for a in range(8)],[[0]*8 for _ in range(8)],[[1]*8 for _ in range(8)]]
    cases=[]
    lines=['#include <stdint.h>','#include <stddef.h>']
    def emit(i,tag,j,ops):
        name=f'c{len(cases)}'
        pairs=[f'uint64_t v{q}=x[{q}];' for q in range(8)]
        lines.append(f'void {name}(const uint64_t *restrict a,uint64_t *restrict b,size_t n,uint64_t mask){{for(size_t k=0;k<n;k++){{const uint64_t *x=a+8*k;uint64_t *y=b+8*k;'+''.join(pairs+ops)+'}}')
        cases.append(dict(root=i,method=tag,index=j,name=name))
    for i in range(100):
        for j in range(8):
            gates,outputs=bp['paths'][8*i+j]
            emit(i,'bp',j,[f'uint64_t v{8+k}=v{a}^v{b};' for k,(a,b) in enumerate(gates)]+[f'y[{k}]=v{v};' for k,v in enumerate(outputs)])
        for row in d['records']:
            if row['root']==i and row['method']=='optimized':
                emit(i,'neural',row['index'],[f'v{g%8} ^= v{g//8};' for g in reversed(row['path'])]+[f'y[{k}]=v{k};' for k in range(8)])
    # Split sources to compile multiple roots in parallel on the allocated node.
    for j in range(0,len(lines)-2,64):
        (out/f'bulk{j:04}.c').write_text('\n'.join(lines[:2]+lines[2+j:2+j+64]))
    (out/'inputs.json').write_text(json.dumps(dict(cases=cases,targets=targets),separators=(',',':')))
    for name in ['affine.c','bench.py','job.sbatch','PLAN.md']:
        shutil.copyfile(here/name,out/name)
    files=sorted([*out.glob('bulk*.c'),*(out/f for f in ['inputs.json','affine.c','bench.py','job.sbatch','PLAN.md'])])
    (out/'staged.sha256').write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in files))
if __name__=='__main__':build(Path(sys.argv[1]))
