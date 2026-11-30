import functools,hashlib,importlib.util,json
from pathlib import Path
import numpy as np
import run
ROOT=Path(__file__).resolve().parent
def load(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
ext=load('ext',ROOT.parent/'noise_composition_extensions/run.py')
nand=load('nand',ROOT.parent/'noise_nand_tree/run.py')
def graph(rng,D):
    widths=[1]+[16]*D;starts=np.cumsum([0]+widths);ch=np.full((starts[-1],2),-1,int)
    for l in range(D):
        for i in range(starts[l],starts[l+1]):ch[i]=rng.choice(np.arange(starts[l+1],starts[l+2]),2,replace=False)
    seen={0};stack=[0]
    while stack:
        i=stack.pop()
        for j in ch[i]:
            if j>=0 and j not in seen:seen.add(j);stack.append(j)
    ix=sorted(seen);mp={v:i for i,v in enumerate(ix)};z=np.array([[mp[a],mp[b]] if a>=0 else [-1,-1] for a,b in ch[ix]])
    assert np.bincount(z[z>=0],minlength=len(z)).max()>1
    return z
def bank(d,mod,D,seed):
    rng=np.random.default_rng(seed);rows=[];h=hashlib.sha256()
    C,K=(2,1) if d=='nand' else mod.DOMAINS[d][:2]
    for jbank in range(16):
        ch=graph(rng,D);N=len(ch);lf=ch[:,0]<0;y=(np.arange(8)+8*jbank)%C;rng.shuffle(y);vs=np.zeros((8,N),int);ks=np.zeros((8,N),int);left=np.arange(8)
        for retry in range(10000):
            if not len(left):break
            v=rng.integers(C,size=(len(left),N));k=rng.integers(K,size=(len(left),N));z=nand.truth(v,ch) if d=='nand' else mod.label(d,v,k,ch);ok=z==y[left];vs[left[ok]]=v[ok];ks[left[ok]]=k[ok];left=left[~ok]
        if len(left):raise RuntimeError((d,D,len(left)))
        x=np.zeros((8,N,C+K),'f');x[:,lf,:C]=np.eye(C)[vs[:,lf]];x[:,~lf,C:]=np.eye(K)[ks[:,~lf]]
        for j in range(8):
            @functools.lru_cache(None)
            def check(i):
                a,b=ch[i]
                if a<0:return int(vs[j,i])
                u,v=check(int(a)),check(int(b))
                return 1-u*v if d=='nand' else mod.scalar(d,int(ks[j,i]),u,v)
            assert check(0)==y[j]
        rows.append((ch,x,y))
        for a in (ch,x,y):h.update(a.tobytes())
    return rows,h.hexdigest()
def main():
    output={}
    for d,mod,files in [('minimax',run,ROOT.glob('results/minimax*.json'))]+[(d,ext,(ROOT.parent/'noise_composition_extensions/results').glob(d+'-*.json')) for d in ('minmax5','sets','tropical','rps')]+[('nand',nand,(ROOT.parent/'noise_generalization_panel/results/noise_nand_tree/results').glob('*.json'))]:
        models=[json.loads(f.read_text()) for f in files if f.stem!='summary'];models=[r for r in models if r['mode'] in ('fixed','noise30')];assert len(models)>0
        out=[]
        for D in (16,32):
            rows,h=bank(d,mod,D,88100+D)
            for r in models:
                w={k:np.asarray(v,'f') for k,v in r['weights'].items()};pall=[];yy=[];cost=0
                for ch,x,y in rows:
                    p=mod.forward(w,x,ch,2*(D+1))[0]
                    if d=='nand':p=np.stack([1-p,p],1)
                    pall.extend(p);yy.extend(y);cost+=len(y)*len(ch)*2*(D+1)
                p=np.array(pall);y=np.array(yy);out.append(dict(depth=D,seed=r['seed'],mode=r['mode'],exact=float(p[np.arange(len(y)),y].mean()),greedy=int((p.argmax(1)==y).sum()),n=len(y),node_ticks=cost,sha256=h))
            print(d,D,[(m,round(np.mean([r['exact'] for r in out if r['depth']==D and r['mode']==m]),4)) for m in ('fixed','noise30')],flush=True)
        output[d]=out
    (ROOT/'dag.json').write_text(json.dumps(output,indent=2)+'\n')
if __name__=='__main__':main()
