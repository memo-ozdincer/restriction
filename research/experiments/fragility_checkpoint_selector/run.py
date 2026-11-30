#!/usr/bin/env python3
"""Two-phase frozen checkpoint selection without reading OOD until frozen choices."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import argparse,copy,hashlib,json,time
import numpy as np
import corridor as c

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'snapshot_research_panel/results/internal_snapshot_reproduction/results'
TICKS=(6,9,12,18,32)
RULES=('native6','robust','robust-coast5','robust-first','final','random')
NATIVE=(192001,64,2,1,2)
OOD={'long18':(192011,64,2,4,6,18),'giant32':(192012,64,2,7,9,32),
     'deeper18':(192013,64,3,3,4,18),'native6':(192014,64,2,1,2,6)}
PRIMARY_MODES={'fixed','independent','permute','same','root-only','late-only','all-shared'}

def weights(cap,field='weights'):
    return {k:np.asarray(v,dtype='f') for k,v in cap[field].items()}
def parameter_hash(P):
    return hashlib.sha256(b''.join(z.tobytes() for z in P.values())).hexdigest()
def filehash(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

class Bank:
    """Pack every internal decision position, enumerate native leaf paths."""
    def __init__(self,spec):
        self.boards=c.bank(*spec);self.n=len(self.boards);self.depth=spec[2]
        bs=[];positions=[];routes=[];self.success_paths=[]
        for b in self.boards:
            start=len(bs);paths=[(b.root,[],[],[])]
            every=[]
            # Enumerate tree decisions and physical traces; terminal verifier only.
            for _ in range(b.depth):
                nxt=[]
                for j,tr,idx,acts in paths:
                    i=len(bs);bs.append(b);positions.append(j)
                    for a,path in enumerate(b.options[j]):
                        nxt.append((path[-1],tr+path,idx+[i],acts+[a]))
                paths=nxt
            for _,tr,idx,acts in paths:every.append((idx,acts,c.explicit_replay(b,tr)))
            assert sum(z[2] for z in every)==1
            self.success_paths.append(next(z for z in every if z[2]))
            routes.append(every)
        self.nb,self.mask,self.x=c.pack(bs);self.rows=np.arange(len(bs));self.valid=self.x[:,:,0,None]
        self.x[self.rows,positions,2]=1
        self.cand=np.array([[p[0] for p in b.options[j]] for b,j in zip(bs,positions)])
        self.route_idx=np.asarray([[z[0] for z in r] for r in routes])
        self.route_act=np.asarray([[z[1] for z in r] for r in routes])
        self.route_rewards=np.asarray([[z[2] for z in r] for r in routes])
        self.success_idx=np.asarray([z[0] for z in self.success_paths])
        self.success_act=np.asarray([z[1] for z in self.success_paths])
        self.padded_nodes=len(bs)*self.x.shape[1]
        self.valid_nodes=int(self.valid.sum())
    def score(self,P,ticks):
        h=np.zeros((*self.x.shape[:2],len(P['out'])),'f');bx=self.x@P['obs']+P['bias'];out={}
        for t in range(1,max(ticks)+1):
            h=np.tanh(h@P['self']+c.gather(h,self.nb,self.mask)@P['near']+bx)*self.valid
            if t in ticks:
                logits=h[self.rows[:,None],self.cand]@P['out']
                logits-=logits.max(axis=1,keepdims=True);pr=np.exp(logits);pr/=pr.sum(axis=1,keepdims=True)
                route=np.prod(pr[self.route_idx,self.route_act].astype(np.float64),axis=-1)
                assert np.max(np.abs(route.sum(1)-1))<3e-7
                exact=(route*self.route_rewards).sum(1)
                conditional=pr[self.success_idx,self.success_act]
                assert np.max(np.abs(exact-np.prod(conditional.astype(np.float64),axis=1)))<1e-10
                out[t]=(exact,conditional)
        return out

def coast(P,cap):
    q=copy.deepcopy(P);m=weights(cap,'optimizer_m');v=weights(cap,'optimizer_v')
    zz={k:np.zeros_like(z) for k,z in q.items()}
    for i in range(1,6):c.update(q,m,v,zz,cap['update']+i,.003)
    drift=float(np.sqrt(sum(np.sum((q[k]-P[k])**2,dtype=np.float64) for k in P)))
    return q,drift

def pick(captures,name):
    def highest(k):return max(range(len(captures)),key=lambda i:(captures[i][k],-i))
    first=next((i for i,r in enumerate(captures) if r['native6']>=.97 and r['robust']>=.90),len(captures)-1)
    rng=np.random.default_rng(int.from_bytes(hashlib.sha256((name+'-fixed-random').encode()).digest()[:8],'little'))
    return dict(native6=highest('native6'),robust=highest('robust'),**{'robust-coast5':highest('robust-coast5'),'robust-first':first,
                                                                   'final':len(captures)-1,'random':int(rng.integers(len(captures)))})
def select_one(f):
    record=json.loads(f.read_text());config=record['config'];native=Bank(NATIVE);out=[]
    captures=record['captures']
    for cap in captures:
        # No access to cap['eval'], record['eval'], record['fresh'] in Phase A.
        P=weights(cap);assert parameter_hash(P)==cap['parameter_hash']
        ev=native.score(P,TICKS);q,drift=coast(P,cap);after=native.score(q,TICKS)
        p=np.stack([ev[t][0] for t in TICKS]);a=np.stack([after[t][0] for t in TICKS])
        out.append(dict(update=cap['update'],parameter_hash=cap['parameter_hash'],native6=float(p[0].mean()),
                        robust=float(p.min(0).mean()),coast5_native6=float(a[0].mean()),coast5_robust=float(a.min(0).mean()),
                        **{'robust-coast5':float(np.minimum(p.min(0),a.min(0)).mean())},coast5_l2=drift,
                        native_by_tick=[float(z.mean()) for z in p]))
    chosen=pick(out,f.stem)
    return f.stem,dict(source_sha256=filehash(f),mode=config['mode'],seed=config['seed'],offset=config.get('select_offset',0),
                       captures=out,choices={k:dict(index=i,update=out[i]['update'],parameter_hash=out[i]['parameter_hash']) for k,i in chosen.items()},
                       forward_padded_node_ticks=2*native.padded_nodes*max(TICKS)*len(out),
                       forward_valid_node_ticks=2*native.valid_nodes*max(TICKS)*len(out))
def files(directory):
    out=[]
    for f in sorted(Path(directory).glob('*.json')):
        if f.name in ('summary.json','gradient_audit.json'):continue
        # Source parser naming convention: all captured runs begin known mode.
        if any(f.stem.startswith(m+'-') for m in PRIMARY_MODES):out.append(f)
    return out
def select(a):
    fs=files(a.source);assert fs
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        runs=dict(pool.map(select_one,fs))
    result=dict(rules=RULES,native=NATIVE,ticks=TICKS,runs=runs)
    path=Path(a.selection);path.write_text(json.dumps(result,indent=2)+'\n')
    path.with_suffix('.sha256').write_text(filehash(path)+'\n')
    print('Phase A frozen',len(runs),'runs',sum(len(x['captures']) for x in runs.values()),'captures',filehash(path),flush=True)
def summarize(ev):
    p,cond=ev
    return dict(exact_mean_success=float(p.mean()),conditional_means=cond.mean(0).tolist(),
                # E[p1*p2] vs E[p1] E[p2] need not match.
                verified_paths=int(len(p)))
def evaluate_one(item):
    f,selection=item;record=json.loads(f.read_text());assert filehash(f)==selection['source_sha256']
    caps=record['captures'];banks={name:Bank(spec[:-1]) for name,spec in OOD.items()}
    chosen={k:z['index'] for k,z in selection['choices'].items()}
    results={};peaks=[]
    for i,cap in enumerate(caps):
        P=weights(cap);assert parameter_hash(P)==cap['parameter_hash']
        long=summarize(banks['long18'].score(P,(18,))[18]);peaks.append(long['exact_mean_success'])
        if i in chosen.values():
            for rule,j in chosen.items():
                if i!=j:continue
                assert selection['choices'][rule]['parameter_hash']==cap['parameter_hash']
                results[rule]={'update':cap['update'],'long18':long}
                for name,spec in OOD.items():
                    if name=='long18':continue
                    results[rule][name]=summarize(banks[name].score(P,(spec[-1],))[spec[-1]])
    i=int(np.argmax(peaks))
    return f.stem,dict(mode=selection['mode'],seed=selection['seed'],offset=selection['offset'],rules=results,
                       oracle_peak=peaks[i],oracle_update=caps[i]['update'],all_long18=peaks)
def summarize_runs(runs):
    groups={
      'discovery': [r for r in runs.values() if r['offset']==0 and 42<=r['seed']<=45],
      'confirmation':[r for r in runs.values() if r['offset']==0 and 46<=r['seed']<=49],
      'offsets':[r for r in runs.values() if r['offset']!=0],
      'base-all':[r for r in runs.values() if r['offset']==0]}
    out={}
    for name,rr in groups.items():
        if not rr:continue
        z={};den=sum(r['oracle_peak']>=.90 for r in rr)
        for rule in RULES:
            pick=[r['rules'][rule] for r in rr];long=[r['long18']['exact_mean_success'] for r in pick]
            z[rule]={'n':len(rr),'mean_long18':float(np.mean(long)),'high90':sum(v>=.9 for v in long),
                     'oracle_high90':den,'capture_rate':sum(v>=.9 for v in long)/den if den else None,
                     'mean_giant32':float(np.mean([r['giant32']['exact_mean_success'] for r in pick])),
                     'mean_deeper18':float(np.mean([r['deeper18']['exact_mean_success'] for r in pick])),
                     'mean_native6':float(np.mean([r['native6']['exact_mean_success'] for r in pick])),
                     'mean_update':float(np.mean([r['update'] for r in pick]))}
        out[name]=z
    return out
def evaluate(a):
    path=Path(a.selection);expected=path.with_suffix('.sha256').read_text().strip();assert filehash(path)==expected
    sel=json.loads(path.read_text());tasks=[(Path(a.source)/(name+'.json'),r) for name,r in sel['runs'].items()]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        runs=dict(pool.map(evaluate_one,tasks))
    summary=summarize_runs(runs)
    result=dict(selection_sha256=expected,ood=OOD,runs=runs,summary=summary)
    Path(a.out).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(summary,indent=2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('phase',choices=('select','evaluate'))
    p.add_argument('--source',default=str(SOURCE));p.add_argument('--selection',default=str(ROOT/'selection.json'))
    p.add_argument('--out',default=str(ROOT/'results.json'));p.add_argument('--workers',type=int,default=6)
    a=p.parse_args();(select if a.phase=='select' else evaluate)(a)
