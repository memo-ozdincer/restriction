import argparse,copy,hashlib,json,math,time
from pathlib import Path
import numpy as np
import baseline as b
import fork as f

MODES=('temporal','jacobian','consistency')
def norm(g):return math.sqrt(sum(float(np.sum(z.astype('d')**2)) for z in g.values()))
def backward_extra(w,ca,extras,direct):
    """Exact BPTT of a loss on clean postactivations, plus local direct weight grads."""
    hist,x,last,idx,a,bb=ca;H=len(w['bias']);dh=np.zeros_like(hist[0][0]);g={k:z.copy() for k,z in direct.items()}
    for j in range(len(hist)-1,-1,-1):
        prev,l,r,z=hist[j];raw=(dh+extras[j])*(1-z*z);flat=raw.reshape(-1,H)
        g['self']+=prev.reshape(-1,H).T@flat;g['left']+=l.reshape(-1,H).T@flat
        g['obs']+=x.reshape(-1,x.shape[-1]).T@flat;g['bias']+=flat.sum(0)
        dh=raw@w['self'].T;q=raw[:,idx]@w['left'].T;dh[:,a]+=q
        if 'right' in w:g['right']+=r.reshape(-1,H).T@flat;dh[:,bb]+=raw[:,idx]@w['right'].T
        else:dh[:,bb]+=q
    return g

def reg_grad(w,ca,eps,mode):
    hist,x,last,idx,a,bb=ca;H=len(w['bias']);g={k:np.zeros_like(z) for k,z in w.items()};B,N,_=x.shape
    if mode=='temporal':
        diff=hist[-1][3]-hist[-2][3];e=2*diff/diff.size;extras=[np.zeros_like(z[3]) for z in hist];extras[-1]=e;extras[-2]=-e
        return backward_extra(w,ca,extras,g),float(np.mean(diff**2)),0,len(hist)*B*N
    if mode=='jacobian':
        # J = d tanh / d input * row-state weight; local Frobenius squared.
        # Left tied matrix counts twice, independently for each child's input.
        mult=1 if 'right' in w else 2
        wl2=mult*np.sum(w['left']**2,axis=0);ws2=np.sum(w['self']**2,axis=0)
        if 'right' in w:wl2=wl2+np.sum(w['right']**2,axis=0)
        mass=np.broadcast_to(ws2,(N,H)).copy();mass[idx]+=wl2
        denom=len(hist)*B*N*H;extras=[];loss=0.
        for prev,l,r,z in hist:
            p=1-z*z;d2=p*p;loss+=float(np.sum(d2*mass)/denom);extras.append(-4*z*p*mass/denom)
            g['self']+=2*w['self']*d2.sum((0,1))/denom
            g['left']+=2*mult*w['left']*d2[:,idx].sum((0,1))/denom
            if 'right' in w:g['right']+=2*w['right']*d2[:,idx].sum((0,1))/denom
        return backward_extra(w,ca,extras,g),loss,0,len(hist)*B*N
    if mode=='consistency':
        # Detached clean state and parents; use true local perturbation of
        # each source coordinate independently, preserving same noise stream.
        loss=0.;denom=len(hist)*B*N*H;bx=x@w['obs']+w['bias']
        for i,(prev,l,r,z) in enumerate(hist):
            p=prev+.3*eps[i];ll=l.copy();rr=r.copy()
            ll[:,idx]+=.3*eps[i][:,a]
            if 'right' in w:
                rr[:,idx]+=.3*eps[i][:,bb];zt=np.tanh(p@w['self']+ll@w['left']+rr@w['right']+bx)
            else:
                ll[:,idx]+=.3*eps[i][:,bb];zt=np.tanh(p@w['self']+ll@w['left']+bx)
            diff=zt-z;loss+=float(np.sum(diff**2)/denom);raw=2*diff*(1-zt*zt)/denom;flat=raw.reshape(-1,H)
            for k,v in [('self',p),('left',ll),('obs',x)]:g[k]+=v.reshape(-1,v.shape[-1]).T@flat
            if 'right' in w:g['right']+=rr.reshape(-1,H).T@flat
            g['bias']+=flat.sum(0)
        return g,loss,len(hist)*B*N,len(hist)*B*N
    raise ValueError(mode)

def batch(tab,w,tr,ar,pr,i):
    D=int(tr.integers(1,min(3,1+(i-1)//300)+1));ch=b.tree(D=D);x,y=b.tasks(tab,tr,24,ch);ih=ch.tobytes()+x.tobytes()+y.tobytes()
    x=np.repeat(x,8,0);y=np.repeat(y,8);B=len(y);eps=pr.standard_normal((6,B,len(ch),16),dtype='f');u=ar.random(B)
    p,ca=b.forward(w,x,ch,6,None,True);ac=(u[:,None]>np.cumsum(p,1)).sum(1).clip(0,p.shape[1]-1);r=(ac==y).astype('f').reshape(-1,8);adv=(r-r.mean(1,keepdims=True)).reshape(-1);dl=p.copy();dl[np.arange(B),ac]-=1;dl*=adv[:,None]/B
    return ca,eps,b.grad(w,ca,dl),dict(attempts=B,wins=int(r.sum()),mixed=int(((r.sum(1)>0)&(r.sum(1)<8)).sum()),forward_node_ticks=6*B*len(ch),backward_node_ticks=6*B*len(ch)),ih,eps.tobytes()+u.tobytes()

def calibrate(tab,state,start):
    w,m,v,rng=copy.deepcopy(state);tr,ar,pr=rng;rs=[];aux={m:[] for m in MODES};loss={m:[] for m in MODES};cost={m:{'forward':0,'backward':0} for m in ('rl',)+MODES}
    for i in range(start,start+16):
        ca,eps,g,cnt,_,_=batch(tab,w,tr,ar,pr,i);rs.append(norm(g));cost['rl']['forward']+=cnt['forward_node_ticks'];cost['rl']['backward']+=cnt['backward_node_ticks']
        for mode in MODES:
            a,l,fc,bc=reg_grad(w,ca,eps,mode);aux[mode].append(norm(a));loss[mode].append(l);cost[mode]['forward']+=fc;cost[mode]['backward']+=bc
    return dict(mean_rl_norm=float(np.mean(rs)),mean_reg_norm={k:float(np.mean(v)) for k,v in aux.items()},mean_loss={k:float(np.mean(v)) for k,v in loss.items()},cost=cost)

def train(tab,state,start,end,mode,lam):
    w,m,v,rng=state;tr,ar,pr=rng;cnt=dict(attempts=0,wins=0,mixed=0,forward_node_ticks=0,backward_node_ticks=0,aux_forward_node_ticks=0,aux_backward_node_ticks=0);inputs=hashlib.sha256();draws=hashlib.sha256();gn=[];rn=[];rloss=[]
    for i in range(start,end+1):
        ca,eps,g,c,ih,dh=batch(tab,w,tr,ar,pr,i);inputs.update(ih);draws.update(dh);a,l,fc,bc=reg_grad(w,ca,eps,mode);gn.append(norm(g));rn.append(norm(a));rloss.append(l)
        for k in g:g[k]+=lam*a[k]
        b.step(w,m,v,g,i)
        for k,z in c.items():cnt[k]+=z
        cnt['aux_forward_node_ticks']+=fc;cnt['aux_backward_node_ticks']+=bc
    cnt.update(task_sha256=inputs.hexdigest(),draw_sha256=draws.hexdigest(),mean_rl_norm=float(np.mean(gn)),mean_reg_norm=float(np.mean(rn)),mean_reg_loss=float(np.mean(rloss)));return cnt

def main(a):
    start=time.time();old=json.loads(Path(a.old).read_text());assert old['qualified'];tab=np.array(old['table']['operation']);state=f.params(tab,old['seed']);w,m,v,_=state
    ct=f.train(tab,state,1,old['config']['prefix'],False);assert ct==old['prefix_counts'] and b.digest(w,m,v)==old['fork'];assert f.snap(w)==old['prefix_weights']
    si=old['config']['prefix']+1;end=si+old['config']['suffix']-1;cal=calibrate(tab,state,si)
    R=dict(table=old['table'],seed=old['seed'],fork=old['fork'],source_sha256=hashlib.sha256(Path(a.old).read_bytes()).hexdigest(),calibration=cal,branches={})
    for mode in MODES:
        for strength in (.25,1.):
            lam=min(100.,strength*cal['mean_rl_norm']/max(cal['mean_reg_norm'][mode],1e-12));st=copy.deepcopy(state);ct=train(tab,st,si,end,mode,lam)
            orig=old['branches']['ordinary']['counts'];assert all(ct[k]==orig[k] for k in ('attempts','forward_node_ticks','backward_node_ticks','task_sha256','draw_sha256'))
            ev=f.eval_all(tab,st[0]);assert all(ev[k]['bank_sha256']==old['branches']['ordinary']['eval'][k]['bank_sha256'] for k in ev if 'bank_sha256' in ev[k])
            key=f'{mode}-{strength:g}';R['branches'][key]=dict(lam=lam,counts=ct,weights=f.snap(st[0]),eval=ev)
            print(Path(a.old).stem,key,'lambda',round(lam,5),'ood',round(ev['irregular-256']['registered']['exact'],3),flush=True)
    R['seconds']=time.time()-start;Path(a.out).write_text(json.dumps(R,separators=(',',':'))+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--old',required=True);p.add_argument('--out',required=True);main(p.parse_args())
