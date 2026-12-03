"""Budget-matched native beam and restarts over the same fixed wire frames."""
import gzip, hashlib, itertools, json, math, subprocess, time
from pathlib import Path
import numpy as np
from fresh import module, exact, D, parent

I=sum(1<<(9*i) for i in range(8))
A=list(itertools.permutations(range(8),2));C=[8*c+t for c,t in A];AI={a:i for i,a in enumerate(A)}
def child(s,c,t):return s^(((s>>(8*c))&255)<<(8*t))
def state(x):return int.from_bytes(np.packbits(x.ravel(),bitorder='little').tobytes(),'little')
def inputs(s):return np.unpackbits(np.array(s,dtype='<u8').view(np.uint8).reshape(-1,8),axis=1,bitorder='little').astype('f')
def search(gold,frames,w,budget,width):
    mats=[[(state(module.orient(x,k,p)),k,p) for k,p in frames] for x in gold]
    cells=[dict(frame=-1,used=0,sols=[],front=[],seen=set()) for _ in gold]
    cached={}
    def restart(i,r):
        r['frame']+=1
        if r['frame']>=len(frames):return
        s=mats[i][r['frame']][0];r['front']=[(0.,s,())];r['seen']={s}
    for i,r in enumerate(cells):restart(i,r)
    while True:
        active={i:r['front'][:budget[i]-r['used']] for i,r in enumerate(cells) if r['used']<budget[i] and r['frame']<len(frames)}
        if not active:break
        missing=list(dict.fromkeys(s for f in active.values() for _,s,_ in f if s not in cached))
        for start in range(0,len(missing),1024):
            states=missing[start:start+1024]; y=module.base.forward(w,inputs(states));y-=np.max(y,axis=1,keepdims=True);y-=np.log(np.exp(y).sum(1,keepdims=True));cached.update(zip(states,y))
        for i,front in active.items():
            r=cells[i]; r['used']+=len(front); candidates={}
            for score,s,path in front:
                for a,(c,t) in enumerate(A):
                    v=child(s,c,t)
                    if v in r['seen']:continue
                    new=score+float(cached[s][a])
                    if v not in candidates or new>candidates[v][0]:
                        candidates[v]=(new,path+(a,))
            if I in candidates:
                _,kind,perm=mats[i][r['frame']]
                seq=[C[a] for a in module.back(candidates[I][1],kind,perm,A,AI)]
                exact(gold[i].tolist(),seq);r['sols'].append(seq);restart(i,r);continue
            nxt=sorted(candidates.items(),key=lambda z:-z[1][0])[:width]
            if not nxt:restart(i,r);continue
            r['front']=[(score,s,path) for s,(score,path) in nxt]
            r['seen'].update(s for _,s,_ in r['front'])
    return [dict(used=r['used'],sols=r['sols']) for r in cells]
def main():
    w,_=module.base.read_checkpoint(module.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl',8)
    frames=json.load(open(parent/'8-summary.json'))['coords'][1:]
    d=json.load(gzip.open(parent/'8-raw.json.gz')); fresh=json.load(gzip.open(D/'fresh.json.gz'))
    inputs=[('gold',d['gold'],[sum(len(r['sequence']) for r in row[1:17]) for row in d['models']['mix']['greedy']]),('fresh',fresh['gold'],[sum(len(r['seq']) for r in row) for row in fresh['cells']['16']['rows']])]
    out={}
    for name,gs,budget in inputs:
        for width in (8,16,4):
            t=time.monotonic();rows=search(np.array(gs,np.uint8),frames,w['pi'],budget,width);t1=time.monotonic()
            payload=[];refs=[]
            for i,r in enumerate(rows):
                assert r['used']==budget[i]
                r['compiled']=[]
                for j,s in enumerate(r['sols']):
                    payload.append(' '.join(map(str,[8,41817+i*50+j,len(s),*s])));refs.append((i,j))
            proc=subprocess.run(['/tmp/consequence-windows'],input='\n'.join(payload)+'\n',text=True,capture_output=True,check=True);results=iter(proc.stdout.splitlines())
            for i,j in refs:
                groups=[json.loads(next(results)) for _ in range(3)]
                for g in groups:exact(gs[i],g['seq'])
                rows[i]['compiled'].append([g['seq'] for g in groups])
            total_raw=sum(min([len(s) for s in r['sols']] or [100]) for r in rows)
            total_comp=sum(min([len(s[0]) for s in r['compiled']] or [100]) for r in rows)
            out[f'{name}-{width}']=dict(rows=rows,raw=total_raw,compiled=total_comp,seconds=t1-t)
            print(name,width,total_raw,total_comp,sum(bool(r['sols']) for r in rows),t1-t,flush=True)
    with gzip.GzipFile(D/'beam.json.gz','wb',mtime=0) as f:f.write(json.dumps(out,separators=(',',':')).encode())
if __name__=='__main__':main()
