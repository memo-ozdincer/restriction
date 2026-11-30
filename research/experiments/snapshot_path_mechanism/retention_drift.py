"""Selected frozen checkpoint and block-splicing diagnosis; no training."""
from pathlib import Path
import argparse,json,hashlib
import numpy as np
import audit,corridor
from portable_pulse import unit,hidden_deltas

BANK=(88131,64,2,4,6)
DONOR=(88132,64,2,4,6)
DOSES=(.5,3.,4.,5.8,7.)
FRAC=(0,.01,.03,.05,.1,.2,.3,.5,.75,1.)
MODES=('fixed-reset','fixed-retain','fixed-skipzero','fixed-momentum-only','same-reset','same-retain')

def pulse(P,S,base,mean):
    r=np.arange(len(base)); true=S['cut'][r,S['correct']]; opp=S['cut'][r,1-S['correct']]
    out={}
    for dose in (*DOSES,0.):
        lev={}
        for label,idx in [('true',true),('opp',opp)]:
            h=base.copy();h[r,idx]=np.clip(h[r,idx]+mean*dose,-1,1)
            lev[label]=[audit.score(P,S,g)['prob'] for g in audit.recurrence(P,S,S['xnone'],32,h)]
        sep=np.asarray(lev['true'])-np.asarray(lev['opp'])
        lev['max_separation_6to32']=float(sep[6:].max())
        lev['median_separation_6to32']=float(np.median(sep[6:]))
        out[str(dose)]=lev
    return out

def mean_direction(P,S):
    d,_=hidden_deltas(P,S,18);n=np.linalg.norm(d,axis=1);v=n>1e-4
    return unit(unit(d[v]).mean(0)) if v.sum()>=2 else None

def analyze(P,reference,origin,S,D,boards):
    tr=audit.recurrence(P,S,S['x'],64)
    no=audit.recurrence(P,S,S['xnone'],64)
    r=np.arange(len(S['x']));cut=S['cut'][r,S['correct']]
    norm=np.asarray([np.linalg.norm(h[r,cut]-z[r,cut],axis=1).mean() for h,z in zip(tr,no)])
    roots=np.asarray([audit.score(P,S,h)['prob'] for h in tr])
    own=mean_direction(P,D)
    row={'drift':float(np.sqrt(sum(np.sum((P[k]-origin[k])**2) for k in P))),
        'block_drift':{k:float(np.linalg.norm(P[k]-origin[k])) for k in P},
        'root_true':roots.tolist(),'root_none':[audit.score(P,S,h)['prob'] for h in no],
        'native_cut_norm':norm.tolist(),
        'full':{str(t):corridor.evaluate(P,boards,t,seed=88133) for t in (6,18,32,48)},
        'original_direction_pulses':pulse(P,S,no[18],reference)}
    if own is not None:
        row['own_direction_pulses']=pulse(P,S,no[18],own)
        row['own_to_origin_cosine']=float(own@reference)
    return row

def load(path):
    r=json.loads(path.read_text());return {k:np.asarray(v,'f') for k,v in r['weights'].items()}

def main(directory,out):
    directory=Path(directory)
    boards=corridor.bank(*BANK);S=audit.setup(boards);D=audit.setup(corridor.bank(*DONOR))
    origin=load(directory/'fork-42.json');ref=mean_direction(origin,D); assert ref is not None
    pp={k:load(directory/f'{k}-42.json') for k in MODES}
    outp={'bank':BANK,'donor':DONOR,'modes':{},'interpolation':{},'splice':{},'hashes':{}}
    outp['hashes']['fork-42']=hashlib.sha256((directory/'fork-42.json').read_bytes()).hexdigest()
    for k,P in dict(origin=origin,**pp).items():
        if k!='origin':outp['hashes'][k]=hashlib.sha256((directory/f'{k}-42.json').read_bytes()).hexdigest()
        z=analyze(P,ref,origin,S,D,boards);outp['modes'][k]=z
        print(k,'native18',round(z['full']['18']['exact_mean_success'],3),'pulse5.8',round(z['original_direction_pulses']['5.8']['max_separation_6to32'],3),flush=True)
    end=pp['fixed-momentum-only']
    for f in FRAC:
        P={k:(origin[k]*(1-f)+end[k]*f).astype('f') for k in origin}
        z=analyze(P,ref,origin,S,D,boards);outp['interpolation'][str(f)]=z
        print('interp',f,'native18',round(z['full']['18']['exact_mean_success'],3),'norm18',round(z['native_cut_norm'][18],3),'pulse5.8',round(z['original_direction_pulses']['5.8']['max_separation_6to32'],3),flush=True)
    for block in origin:
        for tag,start,swap in [('restore',end,origin),('damage',origin,end)]:
            P={k:swap[k] if k==block else start[k] for k in origin}
            name=f'{tag}-{block}';z=analyze(P,ref,origin,S,D,boards);outp['splice'][name]=z
            print(name,'native18',round(z['full']['18']['exact_mean_success'],3),'pulse5.8',round(z['original_direction_pulses']['5.8']['max_separation_6to32'],3),flush=True)
    Path(out).write_text(json.dumps(outp,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--out',default=str(Path(__file__).with_name('retention_drift.json')));a=p.parse_args();main(a.directory,a.out)
