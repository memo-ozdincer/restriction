"""Frozen per-junction information localization audit."""
import argparse,json
from pathlib import Path
import numpy as np
import audit,corridor
from retention_drift import BANK,DONOR,MODES,load,mean_direction

def main(directory,out):
    p=Path(directory);boards=corridor.bank(*BANK);D=audit.setup(corridor.bank(*DONOR))
    origin=load(p/'fork-42.json');direction=mean_direction(origin,D)
    assert direction is not None
    ps={k:load(p/f'{k}-42.json') for k in MODES};end=ps['fixed-momentum-only']
    ps={'origin':origin,**ps,'restore-self':{k:origin[k] if k=='self' else end[k] for k in origin},
                           'restore-near':{k:origin[k] if k=='near' else end[k] for k in origin}}
    r=np.arange(len(boards));nb,mask,x=corridor.pack(boards)
    states=[]
    pos=np.asarray([b.root for b in boards])
    for _ in range(2):
        cand=np.asarray([[p[0] for p in b.options[int(j)]] for b,j in zip(boards,pos)])
        correct=np.asarray([corridor.true_next(b,int(j)) for b,j in zip(boards,pos)])
        arr=x.copy();arr[r,pos,2]=1
        no=arr.copy();no[:,:,1]=0
        S={'nb':nb,'mask':mask,'x':arr,'xnone':no,'cand':cand,'correct':correct}
        states.append(S)
        pos=np.array([b.options[int(j)][k][-1] for b,j,k in zip(boards,pos,correct)])
    result={'bank':BANK,'donor':DONOR,'modes':{}}
    for k,P in ps.items():
        probabilities=[];metrics=[]
        for S in states:
            tr=audit.recurrence(P,S,S['x'],64)
            no=audit.recurrence(P,S,S['xnone'],64)
            t=S['cand'][r,S['correct']];w=S['cand'][r,1-S['correct']]
            row=[];probs=[]
            for h,z in zip(tr,no):
                dt=h[r,t]-z[r,t];dw=h[r,w]-z[r,w]
                margin=(h[r,t]-h[r,w])@P['out']
                prob=1/(1+np.exp(-np.clip(margin,-80,80)))
                probs.append(prob)
                row.append({'prob':float(prob.mean()),'margin':float(margin.mean()),
                            'target_norm':float(np.linalg.norm(dt,axis=1).mean()),
                            'other_norm':float(np.linalg.norm(dw,axis=1).mean()),
                            'target_project':float((dt@direction).mean()),
                            'other_project':float((dw@direction).mean())})
            metrics.append(row);probabilities.append(np.asarray(probs))
        joint=(probabilities[0]*probabilities[1]).mean(axis=1).tolist()
        for t in (6,18,32,48):
            old=corridor.evaluate(P,boards,t,seed=88133)['exact_mean_success']
            assert abs(old-joint[t])<1e-6
        print(k,'j1/j2@18',round(metrics[0][18]['prob'],3),round(metrics[1][18]['prob'],3),
            'j2 target/other projections',round(metrics[1][18]['target_project'],3),round(metrics[1][18]['other_project'],3),flush=True)
        result['modes'][k]={'junctions':metrics,'full':joint}
    Path(out).write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--out',default=str(Path(__file__).with_name('spillover.json')));a=p.parse_args();main(a.directory,a.out)
