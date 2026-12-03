"""Frozen pointer-state interventions on archived same-initialization snapshots."""
from pathlib import Path
import hashlib, sys, json, gzip, time, platform, subprocess
import numpy as np
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent.parent/'latent_block_schedule_20261202'
sys.path.insert(0,str(SOURCE))
import audit as aa
import base_audit as a
N=256
PAIRS=((0,50),(250,300),(550,600),(0,600))
BANKS=(('native',8,4,'random',(1,2,3)),('ood',16,15,'long',(1,4,7,10,14)))
def step(w,q,rows):
    return a.block(w,q,np.concatenate((q,rows),1))
def decode(w,q):
    return a.linear(w,a.norm(w,q[:,0],'final'),'out').argmax(-1)
def run_native(w,x,h):
    q=a.linear(w,x[:,:1],'enc');rows=a.linear(w,x[:,1:],'enc')
    qs=[q];ps=[]
    for t in range(h):
        q=step(w,q,rows);qs.append(q);ps.append(decode(w,q))
    return qs,rows,np.stack(ps,1)
def traj_cross(wP,wR,dP,dR,cut,h,mode):
    q=dP[0][cut];rows=dR[1] if mode=='query' else dP[1]
    before=decode(wR,q)
    ps=[dP[2][:,i] for i in range(cut)]
    for t in range(cut,h):
        q=step(wR,q,rows);ps.append(decode(wR,q))
    return np.stack(ps,1),before
def count(mask):
    return int(mask.sum())
def sums(pa,pb,pred,at,y,cut):
    ca=pa==y;cb=pb==y;cc=pred==y
    da=ca[:,-1];db=cb[:,-1];dc=cc[:,-1]
    rescued=~da & ~db & dc
    damaged=da & db & ~dc
    pp=cc[:,cut-1]
    preany=cc[:,:cut].any(1)
    stable=cc[:,cut:].all(1)
    whole=cc.all(1)
    pats={f'{a_}{b_}{c_}':count((da==a_)&(db==b_)&(dc==c_)) for a_ in (0,1) for b_ in (0,1) for c_ in (0,1)}
    return dict(final=count(dc),path=count(whole),patterns=pats,
                rescue=count(rescued),rescue_mid_wrong=count(rescued&~pp),
                rescue_no_pre_correct=count(rescued&~preany),
                rescue_all_suffix=count(rescued&stable),
                rescue_whole_path=count(rescued&whole),
                damage=count(damaged),damage_mid_correct=count(damaged&pp),
                producer_recipient_decoder_agreement=count(pred[:,cut-1]==at),
                recipient_boundary_correct=count(at==y[:,cut-1]),
                producer_boundary_correct=count(pp),
                rescue_recipient_boundary_wrong=count(rescued&(at!=y[:,cut-1])))
def load_weights(file,keys):
    r=json.loads(file.read_text());w=a.load_pt(file.with_suffix('.pt'))
    for k in keys:assert a.digest(w[k])==r['hashes'][k]
    return {k:w[k] for k in keys}
def main():
    t=time.time();output=[];detail=[];banks={}
    keys=sorted(set('t'+str(q) for pair in PAIRS for q in pair))
    files=sorted((SOURCE/'trajectory/results/pointer').glob('*.json'))
    for bank,n,h,kind,cuts in BANKS:
        x,y=aa.bank(n,h,kind,N,4)
        # Cross-check labels with separately implemented direct matrix lookup.
        target=x[:,0,:16].argmax(1)
        f=np.full((len(x),16),-1,dtype=np.int64)
        f[np.arange(len(x))[:,None],x[:,1:,:16].argmax(2)]=x[:,1:,16:32].argmax(2)
        dy=[]
        for t_ in range(h):target=f[np.arange(len(x)),target];dy.append(target.copy())
        assert np.array_equal(y,np.stack(dy,1))
        banks[bank]=dict(sha256=hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest(),
                         y=y.tolist(),start=x[:,0,:16].argmax(1).tolist(),functions=f.tolist(),key_rows=x[:,1:,:16].argmax(2).tolist())
        for file in files:
            weights=load_weights(file,keys);cache={}
            # Split all evaluations identically; ensure native recurrence equivalence.
            for k,w in weights.items():
                ls=[run_native(w,xx,h) for xx in np.array_split(x,4)]
                qs=[np.concatenate([q[0][i] for q in ls]) for i in range(h+1)]
                rows=np.concatenate([q[1] for q in ls]);ps=np.concatenate([q[2] for q in ls])
                assert np.array_equal(ps,np.concatenate([aa.forward(w,xx,h,'rotate0') for xx in np.array_split(x,4)]).argmax(-1))
                cache[k]=(qs,rows,ps)
            for A,B in PAIRS:
                ka,kb=f't{A}',f't{B}'
                base=dict(bank=bank,file=file.stem,pair=[A,B])
                pa,pb=cache[ka][2],cache[kb][2]
                nat_counts=dict(a_final=count(pa[:,-1]==y[:,-1]),b_final=count(pb[:,-1]==y[:,-1]),
                                both_fail=count((pa[:,-1]!=y[:,-1])&(pb[:,-1]!=y[:,-1])),
                                both_succeed=count((pa[:,-1]==y[:,-1])&(pb[:,-1]==y[:,-1])))
                for cut in cuts:
                    result={**base,'cut':cut,'native':nat_counts,'cross':{}};raw={**base,'cut':cut,'a':pa.tolist(),'b':pb.tolist(),'cross':{}}
                    for direction,kp,kr in [('ab',ka,kb),('ba',kb,ka)]:
                        for mode in ('query','full'):
                            dP=cache[kp];dR=cache[kr];wP=weights[kp];wR=weights[kr]
                            # Exact same-version handoff at same boundary is a negative control.
                            pp,_=traj_cross(wP,wP,dP,dP,cut,h,mode)
                            assert np.array_equal(pp,dP[2])
                            ls=[]
                            for ix in np.array_split(np.arange(len(x)),4):
                                def sub(d):
                                    return ([q[ix] for q in d[0]],d[1][ix],d[2][ix])
                                ls.append(traj_cross(wP,wR,sub(dP),sub(dR),cut,h,mode))
                            pred=np.concatenate([q[0] for q in ls]);at=np.concatenate([q[1] for q in ls])
                            assert np.array_equal(pred[:,:cut],dP[2][:,:cut])
                            label=direction+'_'+mode
                            result['cross'][label]=sums(pa,pb,pred,at,y,cut)
                            raw['cross'][label]=dict(pred=pred.tolist(),recipient_boundary=at.tolist())
                    output.append(result);detail.append(raw)
                print(bank,file.stem,A,B,'both_fail',nat_counts['both_fail'],flush=True)
    manifest=dict(git=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                  dirty=subprocess.check_output(['git','status','--porcelain'],text=True).splitlines(),
                  python=sys.version,numpy=np.__version__,platform=platform.platform(),seed_split=4,N=N,
                  files={f.stem:hashlib.sha256(f.with_suffix('.pt').read_bytes()).hexdigest() for f in files},
                  bank_sha256={k:v['sha256'] for k,v in banks.items()},seconds=time.time()-t,
                  design_sha256=hashlib.sha256((HERE/'PLAN.md').read_bytes()).hexdigest(),
                  source_sha256={str(f.relative_to(SOURCE)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [SOURCE/'audit.py',SOURCE/'base_audit.py']},
                  script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'results.json').write_text(json.dumps(dict(manifest=manifest,panels=output),indent=2)+'\n')
    # Deterministic gzip metadata.
    with gzip.GzipFile(HERE/'traces.json.gz','wb',mtime=0) as z:z.write(json.dumps(dict(banks=banks,panels=detail),separators=(',',':')).encode())
    print('done',len(output),time.time()-t)
if __name__=='__main__':main()
