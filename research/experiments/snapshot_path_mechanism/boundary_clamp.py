"""Frozen counterfactual current-position transmission test."""
import argparse,json
from pathlib import Path
import numpy as np
import audit,corridor
from retention_drift import BANK,load

def run(directory,out):
    p=Path(directory);boards=corridor.bank(*BANK);r=np.arange(len(boards));nb,mask,x=corridor.pack(boards)
    weights={k:load(p/f'{k}-42.json') for k in ('fixed-momentum-only','fixed-retain','same-retain','same-reset')}
    weights={'origin':load(p/'fork-42.json'),**weights}
    result={'bank':BANK,'modes':{}}
    for k,P in weights.items():
        pos=np.array([b.root for b in boards]);probs={}
        for j in range(2):
            cand=np.asarray([[p[0] for p in b.options[int(z)]] for b,z in zip(boards,pos)])
            correct=np.asarray([corridor.true_next(b,int(z)) for b,z in zip(boards,pos)])
            a=x.copy();a[r,pos,2]=1
            b=a.copy();b[:,:,1]=0
            S={'nb':nb,'mask':mask,'x':a,'cand':cand,'correct':correct}
            no=audit.recurrence(P,S,b,64)
            modes={'normal':None,'position':pos,'correct_candidate':cand[r,correct],'other_candidate':cand[r,1-correct]}
            for tag,clip in modes.items():
                states=audit.recurrence(P,S,a,64,ref=no,clamp=clip)
                h=[]
                for s in states:
                    margin=(s[r,cand[r,correct]]-s[r,cand[r,1-correct]])@P['out']
                    h.append(1/(1+np.exp(-np.clip(margin,-80,80))))
                probs.setdefault(tag,[]).append(np.asarray(h))
            pos=np.array([board.options[int(z)][b][-1] for board,z,b in zip(boards,pos,correct)])
        row={}
        for tag,pair in probs.items():
            row[tag]={'root':pair[0].mean(axis=1).tolist(),'second':pair[1].mean(axis=1).tolist(),
                      'full':(pair[0]*pair[1]).mean(axis=1).tolist()}
        print(k,'normal/position full',[round(row[m]['full'][18],3) for m in ('normal','position')],flush=True)
        result['modes'][k]=row
    Path(out).write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--out',default=str(Path(__file__).with_name('boundary_clamp.json')));a=p.parse_args();run(a.directory,a.out)
