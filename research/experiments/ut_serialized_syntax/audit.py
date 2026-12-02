"""Independent NumPy verification, using prior pilot's frozen evaluator."""
import hashlib,importlib.util,json
from pathlib import Path
import numpy as np
P=Path(__file__).parent
spec=importlib.util.spec_from_file_location('previous_audit',P.parent/'ut_serialized_pilot'/'audit.py');base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)

def serialize(x,fmt):
    # Independent iterative delimiter insertion from prefix token stream.
    out=[5];stack=[]
    for t in x[1:]:
        out.append(t)
        if t>=3:
            if fmt=='inert':out.append(6)
            stack.append(2)
        else:
            for j in range(len(stack)-1,-1,-1):
                stack[j]-=1
                if stack[j]:break
                stack.pop()
                if fmt=='closing':out.append(6)
    assert not stack
    return out

def cast(x,fmt):return np.array([serialize(s,fmt) for s in x])

def check(w,e,fmt):
    errors=[]
    for n,T in ((2,4),(3,4),(4,4),(8,16),(16,32)):
        x,y=base.bank(np.random.default_rng(8700+n),n,64)
        a,b,c,d=base.pairbank(np.random.default_rng(9700+n),n,64)
        p,pa,pc=[np.concatenate([base.predict(w,t,T) for t in np.array_split(cast(z,fmt),4)]) for z in (x,a,c)]
        r=e[f'{n}-{T}'];errors.extend([base.check_metrics(p,y,r),base.check_metrics(pa,b,r['pair_a']),base.check_metrics(pc,d,r['pair_b'])])
        assert int(((pa.argmax(1)==b)&(pc.argmax(1)==d)).sum())==r['pair_both']
    x=np.array([[5,t,i,j] for t in (3,4) for i in range(3) for j in range(3)])
    y=np.array([base.oracle(s[1:]) for s in x]);errors.append(base.check_metrics(base.predict(w,cast(x,fmt),4),y,e['primitive']))
    return max(errors)

def banks(seed,fmt,phase):
    off=0 if phase=='prefix' else 70000;nsteps=1800 if phase=='prefix' else 1200
    r=np.random.default_rng(seed+10000+off);s=hashlib.sha256();z=hashlib.sha256();token=pair=0
    for i in range(nsteps):
        cap=2 if phase=='prefix' and i<400 else 3 if phase=='prefix' and i<1000 else 4
        n=int(r.integers(2,cap+1));x,y=base.bank(r,n,16);s.update(x.tobytes()+y.tobytes());srt=cast(x,fmt);z.update(srt.tobytes()+y.tobytes())
        token+=64*srt.shape[1]*4;pair+=64*srt.shape[1]**2*4
    return dict(semantic_bank_sha256=s.hexdigest(),serialized_bank_sha256=z.hexdigest(),token_ticks=token,pair_ticks=pair,updates=nsteps,attempts=nsteps*64)

def main():
    records={}
    for line in (P/'results.sha256').read_text().splitlines():
        h,path=line.split();p=P/path;assert base.sha(p)==h
        d=json.loads(p.read_text());c=d['config'];records[(c['seed'],c['format'])]=d
    assert set(records)=={(s,f) for s in (42,43) for f in ('raw','inert','closing')}
    errors=[];rows=[]
    for (seed,fmt),r in sorted(records.items()):
        pref=r['prefix'];e=pref['eval'];q=e['primitive']['greedy']==18 and e['4-4']['greedy']>=58;assert q==r['qualifies']
        assert set(r['branches'])==({'fixed','noise'} if q else set())
        for k,v in banks(seed,fmt,'prefix').items():assert pref['counts'][k]==v
        sem=records[seed,'raw']['prefix']['counts']['semantic_bank_sha256']
        assert pref['counts']['semantic_bank_sha256']==sem
        if fmt=='closing':
            c=records[seed,'inert']['prefix']['counts'];assert pref['counts']['token_ticks']==c['token_ticks'] and pref['counts']['pair_ticks']==c['pair_ticks']
        errors.append(check(pref['weights'],e,fmt))
        b={}
        for mode,d in r['branches'].items():
            for k,v in banks(seed,fmt,'suffix').items():assert d['counts'][k]==v
            errors.append(check(d['weights'],d['eval'],fmt));b[mode]=dict(counts=d['counts'],eval=d['eval'])
        rows.append(dict(seed=seed,format=fmt,qualifies=q,prefix=dict(counts=pref['counts'],eval=e,sha256=pref['sha256']),branches=b,params=r['params'],seconds=r['seconds']))
        print(seed,fmt,'qualified',q,'primitive',e['primitive']['greedy'],'size3',e['3-4']['greedy'],'native4',e['4-4']['greedy'],'OOD16',e['16-32']['greedy'],'16pair',e['16-32']['pair_both'],flush=True)
    (P/'audit.json').write_text(json.dumps(dict(rows=rows,max_probability_error=max(errors)),indent=2)+'\n')
if __name__=='__main__':main()
