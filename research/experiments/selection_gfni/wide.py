from pathlib import Path
import gzip
import hashlib
import json
import sys
import shutil
from collections import Counter
from itertools import combinations

here=Path(__file__).resolve().parent
def build(out):
    out.mkdir(parents=True,exist_ok=True)
    rows=json.load(gzip.open(here.parent/'selection_applications/fixed.json.gz'))
    table=[];cases=[]; sources=[]
    pre='#include <stddef.h>\n#include <stdint.h>\n#include <immintrin.h>\n'
    def emit(i,n,family,body):
        name=f'w{len(cases)}'
        cases.append(dict(root=i,method=family,name=name))
        return f'void {name}(const uint64_t *restrict a,uint64_t *restrict b,size_t count,const uint64_t *m){{for(size_t k=0;k<count;k++){{const uint64_t *x=a+{n}*k;uint64_t *y=b+{n}*k;'+''.join(body)+'}}'
    for i,r in enumerate(rows):
        n=r['n'];m=r['x'];line=[]
        cells=[]
        for row in range(n//8):
            cells.append([sum(m[8*row+a][8*col+b]<<(8*a+b) for a in range(8) for b in range(8)) for col in range(n//8)])
        table.append(dict(name=r['name'],n=n,kind=r['kind'],matrix=m,tiles=cells))
        section=(here/'affine.c').read_text().split('void affine(')[0]
        def gcc_tile(fixed):
            z=[f'__m512i t{j}=_mm512_gf2p8affine_epi64_epi8(_mm512_set1_epi64(0x0102040810204080ULL),_mm512_permutexvar_epi8(_mm512_load_si512(pack),_mm512_loadu_si512(x+{8*j})),0);' for j in range(n//8)]
            for a,blockrow in enumerate(cells):
                frags=[]
                for j,v in enumerate(blockrow):
                    if fixed and not v:continue
                    mask=f'{v}ULL' if fixed else f'm[{a*(n//8)+j}]'
                    frags.append(f'_mm512_gf2p8affine_epi64_epi8(_mm512_set1_epi64({mask}),t{j},0)')
                res=frags[0]
                for frag in frags[1:]:
                    res=f'_mm512_xor_si512({res},{frag})'
                z.append(f'_mm512_storeu_si512(y+{8*a},_mm512_permutexvar_epi8(_mm512_load_si512(unpack),{res}));')
            return z
        for mode in [False,True]:
            line.append(emit(i,n,'affine_fixed' if mode else 'affine_generic',gcc_tile(mode)))
        start=[f'uint64_t v{k}=x[{k}];' for k in range(n)]
        finish=[f'y[{k}]=v{k};' for k in range(n)]
        def add_slp(ops,outputs,family):
            line.append(emit(i,n,family,start+[f'v{t}^=v{c};' for c,t in ops]+[f'y[{k}]=v{v};' for k,v in enumerate(outputs)]))
        for j in r['arms']['alpha']['ids']['screen8']:
            seq=r['arms']['alpha']['candidates'][j]['opt']
            if seq is not None:
                add_slp([divmod(g,n) for g in reversed(seq)],range(n),'alpha')
        for ref in r['refs']:
            if 'forward' not in ref:continue
            # The trailing swaps added by the gate-cost checker need only
            # permute output stores in a classical CPU implementation.
            ops=ref['forward'][:ref['gates']]
            forms=[1<<a for a in range(n)]
            for c,t in ops:forms[t]^=forms[c]
            cols=[sum(bit<<a for a,bit in enumerate(rr)) for rr in m]
            assert set(cols)==set(forms)
            add_slp(ops,[forms.index(x) for x in cols],'supplied')
        # Direct frequent-pair sharing, same deterministic construction as the 8-wire test.
        sets=[{k for k,v in enumerate(rr) if v} for rr in m]
        mid=[];count=n
        while True:
            counts=Counter(p for s in sets for p in combinations(sorted(s),2))
            if not counts or max(counts.values())<2:break
            a,b=min(counts,key=lambda v:(-counts[v],v))
            mid.append(f'uint64_t v{count}=v{a}^v{b};')
            for s in sets:
                if a in s and b in s:s.remove(a);s.remove(b);s.add(count)
            count+=1
        line.append(emit(i,n,'cse',start+mid+[f'y[{k}]='+'^'.join(f'v{v}' for v in sorted(s))+';' for k,s in enumerate(sets)]))
        file=out/f'wide{i}.c';file.write_text(section+'\n'+'\n'.join(line));sources.append(file)
    (out/'wide.json').write_text(json.dumps(dict(roots=table,cases=cases),separators=(',',':')))
    for src in ['wide_bench.py','wide.sbatch','affine.c','PLAN.md']:
        shutil.copyfile(here/src,out/src)
    files=sources+[out/x for x in ['wide.json','wide_bench.py','wide.sbatch','affine.c','PLAN.md']]
    (out/'wide.sha256').write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in files))
if __name__=='__main__':build(Path(sys.argv[1]))
