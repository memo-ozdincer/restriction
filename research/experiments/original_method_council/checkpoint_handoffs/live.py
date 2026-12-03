"""Single-seed outcome-driven, version-mixed partial-rollout diagnostic."""
import sys,json,time,copy,hashlib,platform
from pathlib import Path
import numpy as np,torch
from torch.nn import functional as F
import base,soft_base as sb
ROOT=Path(__file__).resolve().parent
SEED=44;START=550;PAIRS=25
def generate(dr,pr):
    h=int(dr.integers(1,5));x,f,s=base.tables(dr,base.BATCH,8);y=base.target(f,s,h)
    x=torch.from_numpy(np.repeat(x,base.G,0));yr=np.repeat(y,base.G)
    eps=.25*torch.randn(h,len(x),1,base.W,generator=pr)
    return x,yr,h,eps
def policy(m,x,h,q=None,cut=0,trajectory=False):
    e=m.enc(x);rows=e[:,1:]
    if q is None:q=e[:,:1]
    preds=[]
    for _ in range(cut,h):
        q=m.block(q,torch.cat((q,rows),1))
        if trajectory:preds.append(m.out(m.final(q[:,0])))
    return torch.stack(preds,1) if trajectory else m.out(m.final(q[:,0]))
@torch.no_grad()
def prefix(m,x,cut):
    e=m.enc(x);q=e[:,:1];rows=e[:,1:];p=[]
    for _ in range(cut):q=m.block(q,torch.cat((q,rows),1));p.append(m.out(m.final(q[:,0])).argmax(-1).numpy())
    return q.detach(),p
def sample(logits,u,y):
    pp=logits.detach().softmax(-1).numpy()
    act=np.minimum((u[:,None]>np.cumsum(pp,axis=1)).sum(1),base.C-1)
    scores=(act==y).astype('f').reshape(base.BATCH,base.G)
    return act,scores
def mg(s):return (s.sum(1)>0)&(s.sum(1)<base.G)
def update(m,opt,batch,u,cnt,logits=None):
    x,y,h,eps=batch
    if logits is None:logits=m(x,h)
    act,scores=sample(logits,u,y)
    adv=(scores-scores.mean(1,keepdims=True)).reshape(-1)
    loss=(F.cross_entropy(logits,torch.from_numpy(act),reduction='none')*torch.from_numpy(adv)).mean()
    opt.zero_grad();loss.backward();norm=torch.nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step()
    cnt['data_digest'].update(x.numpy()[::base.G].tobytes()+y[::base.G].tobytes()+bytes([h]))
    cnt['noise_digest'].update(eps.numpy().tobytes());cnt['action_digest'].update(u.tobytes())
    cnt['updates']+=1;cnt['attempts']+=len(x);cnt['wins']+=int(scores.sum());cnt['mixed']+=int(mg(scores).sum());cnt['nonzero_grad']+=int(norm>1e-10);cnt['node_ticks']+=len(x)*h;cnt['attention_pair_ticks']+=len(x)*h*x.shape[1]
    return act,scores,float(norm),float(loss.detach())
def dup(m,opt,dr,ar,pr):
    n=copy.deepcopy(m);o=copy.deepcopy(opt.state_dict());no=torch.optim.Adam(n.parameters(),lr=.003);no.load_state_dict(o)
    nd=np.random.default_rng();nd.bit_generator.state=copy.deepcopy(dr.bit_generator.state)
    na=np.random.default_rng();na.bit_generator.state=copy.deepcopy(ar.bit_generator.state)
    np_=torch.Generator();np_.set_state(pr.get_state())
    assert base.digest(n,no)==base.digest(m,opt)
    return n,no,nd,na,np_
@torch.no_grad()
def split4(m):
    out={}
    for n,h,kind in ((8,4,'random'),(16,15,'long')):
        rng=np.random.default_rng(2061200+40000+100*n+h+100000*int(kind=='long'));x,f,s=base.tables(rng,256,n,kind=='long')
        traj=np.stack([base.target(f,s,j+1) for j in range(h)],1)
        pred=torch.cat([m(torch.from_numpy(x_),h,trajectory=True) for x_ in np.array_split(x,4)]).argmax(-1).numpy()
        c=pred==traj
        out[kind]=dict(final=int(c[:,-1].sum()),whole=int(c.all(1).sum()),trajectory=c.sum(0).tolist(),bank_sha256=hashlib.sha256(x.tobytes()+traj.tobytes()).hexdigest(),pred=pred.tolist(),truth=traj.tolist())
    return out
def main():
    t=time.time();torch.set_num_threads(1);torch.set_num_interop_threads(1)
    m,o,dr,ar,pr,rec=sb.load(SEED,'hard');c=base.counters()
    for i in range(START):
        h=int(dr.integers(1,5));base.update(m,o,'rl',h,dr,ar,pr,c)
    ref=json.loads((ROOT/'44-rl.json').read_text())
    assert base.digest(m)==ref['hashes']['t550'],(base.digest(m),ref['hashes']['t550'])
    init=base.digest(m,o);start_eval=base.evaluate(m);start_split=split4(m)
    out={}
    for arm in ('ordinary','stop','live'):
        mm,oo,dd,aa,pp=dup(m,o,dr,ar,pr);cnt=base.counters();audit=[];audit_tick=0;backprop_ticks=0
        for i in range(PAIRS):
            B=generate(dd,pp);A=generate(dd,pp);x,y,h,_=A;cut=h//2
            # Previous-version audit plus actual prefix only in live arm.
            with torch.no_grad():old=mm(x,h,trajectory=True)
            oldq,oldp=prefix(mm,x,cut) if arm=='live' and cut else (None,[])
            uB=aa.random(len(B[0]));update(mm,oo,B,uB,cnt)
            beforeA=base.digest(mm)
            with torch.no_grad():new=mm(x,h,trajectory=True)
            uA=aa.random(len(x));olda,olds=sample(old[:,-1],uA,y);newa,news=sample(new[:,-1],uA,y)
            if arm in ('stop','live') and cut:
                q,p=(oldq,oldp) if arm=='live' else prefix(mm,x,cut)
                # Split detached state, re-encode input rows at current version.
                z=policy(mm,x,h,q,cut,True);actual=z[:,-1]
                trace=np.concatenate([np.stack(p,1),z.detach().argmax(-1).numpy()],1)
                backprop_ticks+=len(x)*(h-cut)
            else:
                # Original forward (not diagnostic helper) to preserve exact baseline.
                actual=mm(x,h)
                trace=new.argmax(-1).numpy();backprop_ticks+=len(x)*h
            a,s,norm,loss=update(mm,oo,A,uA,cnt,actual)
            if arm!='live' or not cut:
                assert np.array_equal(a,newa) and np.array_equal(s,news),('same-version mismatch',arm,i)
            op=old.argmax(-1).numpy();np_=new.argmax(-1).numpy()
            act_mixed=mg(s);om=mg(olds);nm=mg(news)
            truth=[]
            for xx in x.numpy()[::base.G]:
                mapping={int(row[:16].argmax()):int(row[16:32].argmax()) for row in xx[1:]};key=int(xx[0,:16].argmax());v=[]
                for _ in range(h):key=mapping[key];v.append(key)
                truth.append(v)
            assert np.array_equal(np.array(truth)[:,-1],y[::base.G])
            trace=trace[::base.G];op=op[::base.G];np_=np_[::base.G];target=np.array(truth)
            greedy_cross=(op[:,-1]!=target[:,-1])&(np_[:,-1]!=target[:,-1])&(trace[:,-1]==target[:,-1])
            stats=dict(pair=i+1,h=h,cut=cut,greedy_cross_only=int(greedy_cross.sum()),actual_mixed=int(act_mixed.sum()),old_mixed=int(om.sum()),new_mixed=int(nm.sum()),actual_wins=int(s.sum()),old_wins=int(olds.sum()),new_wins=int(news.sum()),
                       crossed_mixed_both_homogeneous=int((act_mixed&~om&~nm).sum()),crossed_mixed_both_all_fail=int((act_mixed&(olds.sum(1)==0)&(news.sum(1)==0)).sum()),
                       cross_sample_only_success=int(((s==1)&(olds==0)&(news==0)).sum()),cross_sample_only_failure=int(((s==0)&(olds==1)&(news==1)).sum()),prefix_detached=bool(arm!='ordinary' and cut),grad_norm=norm,loss=loss,pre_A_weight_hash=beforeA,
                       old_actions=olda.reshape(base.BATCH,base.G).tolist(),new_actions=newa.reshape(base.BATCH,base.G).tolist(),actions=a.reshape(base.BATCH,base.G).tolist(),truth=truth,old_trace=op.tolist(),new_trace=np_.tolist(),actual_trace=trace.tolist(),
                       input_rows=x.numpy()[::base.G,:, :16].argmax(2).tolist(),row_values=x.numpy()[::base.G,1:,16:32].argmax(2).tolist())
            audit_tick+=2*len(x)*h;backprop_ticks+=len(B[0])*B[2];audit.append(stats)
        final=base.digest(mm)
        if arm=='ordinary':assert final==ref['hashes']['t600'],(final,ref['hashes']['t600'])
        out[arm]=dict(final=final,counts=base.seal(cnt),training_backprop_ticks=backprop_ticks,extra_audit_forward_ticks=audit_tick,eval=base.evaluate(mm),split4=split4(mm),audit=audit)
        torch.save(mm.state_dict(),ROOT/(arm+'.pt'))
        print(arm,final,out[arm]['split4']['long']['final'],flush=True)
    for key in ('data_digest','noise_digest','action_digest','attempts','node_ticks','attention_pair_ticks'):assert len({v['counts'][key] for v in out.values()})==1,key
    result=dict(seed=SEED,source=init,historical_prefix_counts=base.seal(c),reference_t550=ref['hashes']['t550'],reference_t600=ref['hashes']['t600'],start_eval=start_eval,start_split4=start_split,arms=out,torch=torch.__version__,numpy=np.__version__,platform=platform.platform(),seconds=time.time()-t)
    (ROOT/'live_results.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
if __name__=='__main__':main()
