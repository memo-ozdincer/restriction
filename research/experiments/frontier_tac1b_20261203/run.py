import argparse,json,time,hashlib,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
MODES=('pos_anchor','signed_anchor','rft_anchor')
SCALES=(.3,.4,.5,.6,.7,.8,.9,1.,1.1,1.2)
def source_context(src):
    sys.path.insert(0,str(src))
    import base_train as bt
    import evaluate as ev
    return bt,ev

def make_bank(src,out):
    d=np.load(src/'train.npz'); r=np.load(src/'failure/raw.npz')
    steps,B,G,H=r['actions'].shape; X=d['states'];T=d['T'];goal=int(d['goal']);n=len(X)
    forbid=np.zeros(n,bool);forbid[d['forbid']]=True
    full=[];easy=[];easy_roots=[];state_rows=[];summary=json.load(open(src/'failure/summary.json'))
    acts=list(__import__('itertools').permutations(range(4),2))
    for i in range(steps):
        roots=r['roots'][i];bud=r['budgets'][i];a=r['actions'][i].reshape(B*G,H)
        assert np.array_equal(roots,summary['rows'][i]['roots']) and np.array_equal(bud,summary['rows'][i]['budget'])
        assert np.all(~forbid[roots]);cur=np.repeat(roots,G);valid=np.ones(B*G,bool);done=np.zeros(B*G,bool);ss=np.full_like(a,-1,dtype=np.int32)
        for h in range(H):
            ix=np.flatnonzero((h<np.repeat(bud,G))&~done)
            assert np.array_equal(ix,np.flatnonzero(a[:,h]>=0))
            old=cur[ix];aa=a[ix,h];ns=T[old,aa];packed=d['packed'][old].astype(np.uint16);want=packed.copy()
            for k,(u,v) in enumerate(acts):
                sel=aa==k;want[sel]^=((packed[sel]>>(4*u))&15)<<(4*v)
            assert np.array_equal(want,d['packed'][ns])
            ss[ix,h]=old;cur[ix]=ns;valid[ix]&=~forbid[ns];done[ix]|=ns==goal
        valid=valid.reshape(B,G);success=done.reshape(B,G);assert np.array_equal(valid,r['valid'][i]) and np.array_equal(success,r['success'][i])
        hit=(valid&success).sum(1);nr=valid.sum(1);mu=hit/np.maximum(nr,1);std=np.sqrt(mu*(1-mu));mixed=(hit>0)&(hit<nr)
        assert np.array_equal(hit,summary['rows'][i]['valid_success']) and np.array_equal(nr,summary['rows'][i]['valid']) and np.array_equal(mixed,summary['rows'][i]['mixed'])
        for j in range(B):
            paths=[bytes(x) for x,g,v in zip(r['actions'][i,j],success[j],valid[j]) if v and not g]
            assert len(paths)==len(set(paths))==summary['rows'][i]['excluded'][j]
        adv=((success-mu[:,None])/(std[:,None]+1e-8)*valid*mixed[:,None]).astype('f').ravel()
        # same positive weights exactly; RFT equal valid-hit group weights, including all successes.
        rft=((valid&success)/np.maximum(hit[:,None],1)/B).astype('f').ravel()
        validf=valid.ravel();hitf=success.ravel()&validf
        easy_roots.extend(roots[8:][hit[8:]>0].tolist())
        for k in np.flatnonzero(hitf & (np.arange(B*G)>=8*G)):
            L=int((a[k]>=0).sum());easy.append((ss[k,:L].copy(),a[k,:L].copy()))
        use=(a>=0)&validf[:,None];s=ss[use];x=a[use];assert not forbid[s].any()
        idx=np.broadcast_to(np.arange(B*G)[:,None],a.shape)[use]
        # store counts in sparse per-update row union
        u,mapping=np.unique(s,return_inverse=True);counts=np.zeros((3,len(u),12),np.float32)
        for j,coeff in enumerate((np.maximum(adv,0)/(B*G),adv/(B*G),rft)):
            np.add.at(counts[j],(mapping,x),coeff[idx])
        full.append((u,counts));state_rows.append(len(u))
    rng=np.random.default_rng(80319)
    eidx=rng.choice(len(easy),256,replace=len(easy)<256)
    ease= [easy[k] for k in eidx];pool=np.unique(np.concatenate([s for s,a in easy]));anchors=np.sort(rng.choice(pool,min(len(pool),256),replace=False))
    replay=np.zeros((n,12),np.float32)
    for s,a in ease:np.add.at(replay,(s,a),np.float32(.1/256))
    ar=np.flatnonzero(np.any(replay,axis=1));assert not forbid[anchors].any() and not forbid[ar].any()
    np.savez_compressed(out/'anchor.npz',kl_rows=anchors,replay_rows=ar,replay_counts=replay[ar],selected_easy_indices=eidx)
    # use ragged arrays as separate keys, no pickle
    rp=np.unique(easy_roots);panel=np.sort(rng.choice(rp,min(len(rp),256),replace=False))
    bank={'kl_rows':anchors,'replay_rows':ar,'replay_counts':replay[ar],'competence_panel':panel}
    for i,(u,c) in enumerate(full):bank[f'rows_{i}']=u;bank[f'counts_{i}']=c
    np.savez_compressed(out/'bank.npz',**bank)
    info=dict(proposals=int(np.prod(r['success'].shape)),valid=int(r['valid'].sum()),hits=int((r['success']&r['valid']).sum()),steps=steps,logical=int((r['actions']>=0).sum()),eligible_easy_hits=len(easy),kl_rows=len(anchors),replay_rows=len(ar),sum_bank_rows=sum(state_rows))
    assert info['logical']==summary['logical'];(out/'bank.json').write_text(json.dumps(info,indent=2)+'\n');print(info)
def train(src,out,mode,scale):
    bt,ev=source_context(src);bt.LR=4e-5*scale
    d=np.load(src/'train.npz');X=d['states'];w=dict(np.load(src/'failure/initial.npz'));ref={k:x.copy() for k,x in w.items()};m={k:np.zeros_like(x) for k,x in w.items()};v={k:x.copy() for k,x in m.items()}
    bank=np.load(out/'bank.npz');kr=bank['kl_rows'];rr=bank['replay_rows'];rc=bank['replay_counts'];pref=bt.prob(bt.logits(ref,X[kr])).astype('f')
    # Exact shortest-path closure of fixed admitted training-only easy roots. Diagnostic only.
    panel=bank['competence_panel'];closure=set(panel.tolist());front=list(closure)
    for a in front:
        for x in ev.T[a]:
            if ev.dist[x]==ev.dist[a]-1 and int(x) not in closure:closure.add(int(x));front.append(int(x))
    crows=np.array(sorted(closure));cq=np.zeros(len(X));cq[ev.goal]=1
    def competence(w):
        p=bt.prob(bt.logits(w,X[crows]));cq.fill(0);cq[ev.goal]=1
        for dd in range(1,int(ev.dist[panel].max())+1):
            z=np.flatnonzero(ev.dist[crows]==dd);rrr=crows[z];t=ev.T[rrr];cq[rrr]=(p[z]*cq[t]*(ev.dist[t]==dd-1)).sum(1)
        return float(cq[panel].mean())
    cbase=competence(ref)
    arm=out/f'{mode}_{scale:g}';arm.mkdir(exist_ok=False);hist=[];diag={};start=time.monotonic();c=2 if mode.startswith('rft') else 1 if mode.startswith('signed') else 0;anchor=mode.endswith('anchor')
    for i in range(160):
        u=bank[f'rows_{i}'];cnt=bank[f'counts_{i}'][c];rows=np.union1d(np.union1d(u,kr),rr);z=bt.logits(w,X[rows]);pp=bt.prob(z).astype('f')
        ix=np.searchsorted(rows,u);cc=np.zeros_like(pp);cc[ix]=cnt
        if anchor:cc[np.searchsorted(rows,rr)]+=rc
        g=pp*cc.sum(1,keepdims=True)-cc
        if anchor:g[np.searchsorted(rows,kr)]+=(.1/len(kr))*(pp[np.searchsorted(rows,kr)]-pref)
        grads=bt.backward(w,X[rows],g);norm=float(np.sqrt(sum(np.sum(x.astype('d')**2) for x in grads.values())))
        old={k:x.copy() for k,x in w.items()};bt.adam(w,grads,m,v,i+1);update_norm=float(np.sqrt(sum(np.sum((x.astype("d")-old[k])**2) for k,x in w.items())))
        cp=competence(w)
        hist.append(dict(step=i+1,training_competence=cp,delta_training_competence=cp-cbase,rows=len(rows),positive=float(cnt[cnt>0].sum()),negative=float(cnt[cnt<0].sum()),gradient_norm=norm,update_norm=update_norm))
        if i==0:diag['0']=ev.metrics(ref)
        diag[str(i+1)]=ev.metrics(w)
        if (i+1)%40==0:print(mode,scale,i+1,diag[str(i+1)]['test']['mean'],diag[str(i+1)]['all']['mean'],flush=True)
    bt.save(w,arm/'final.npz');(arm/'report.json').write_text(json.dumps(dict(mode=mode,lr_scale=scale,source_lr=4e-5,updates=160,training_competence_panel_n=len(panel),training_competence_closure_rows=len(crows),training_competence_baseline=cbase,wall=time.monotonic()-start,history=hist,metrics=diag),indent=2)+'\n')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--source',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--prepare',action='store_true');a.add_argument('--mode',choices=MODES);a.add_argument('--scale',type=float,choices=SCALES);p=a.parse_args();p.source=p.source.resolve();p.out=p.out.resolve()
    if p.prepare:make_bank(p.source,p.out)
    else:train(p.source,p.out,p.mode,p.scale)
