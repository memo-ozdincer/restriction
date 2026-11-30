import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import numpy as np
import argparse, json, time, hashlib, copy
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from graph import *

def encode(st):
    # one-hot padded word positions; no distance oracle, structural heuristics or goal.
    F=np.zeros((len(st),2,10,5),np.uint8)
    F[:,:,:,0]=1
    lut={c:i+1 for i,c in enumerate(SIGNS)}
    for n,p in enumerate(st):
        for i,w in enumerate(p):
            for j,c in enumerate(w):
                F[n,i,j,0]=0; F[n,i,j,lut[c]]=1
    return F.reshape(len(st),-1)

class Policy:
    def __init__(self,seed):
        rng=np.random.default_rng(seed)
        self.w=[(rng.standard_normal((100,32))*.1).astype(np.float32),np.zeros(32,np.float32),(rng.standard_normal((32,12))*.1).astype(np.float32),np.zeros(12,np.float32)]
        self.m=[np.zeros_like(w) for w in self.w]
        self.v=[np.zeros_like(w) for w in self.w]
        self.n=0
    def probs(self,s,back=False):
        x=F[s].astype(np.float32)
        h=np.tanh(x@self.w[0]+self.w[1])
        logits=h@self.w[2]+self.w[3]
        logits[T[s]<0]=-1e9
        z=np.exp(logits-logits.max(1,keepdims=True)); p=z/z.sum(1,keepdims=True)
        return (p,x,h) if back else p
    def train(self,ss,aa,adv):
        n=len(ss)
        g=[np.zeros_like(w) for w in self.w]
        for j in range(0,n,4096):
            s,a,b=ss[j:j+4096],aa[j:j+4096],adv[j:j+4096]
            p,x,h=self.probs(s,True)
            z=-p
            z[np.arange(len(a)),a]+=1
            z*=b[:,None]/n
            g[2]+=h.T@z;g[3]+=z.sum(0)
            u=(z@self.w[2].T)*(1-h*h)
            g[0]+=x.T@u;g[1]+=u.sum(0)
        if not any(np.any(q!=0) for q in g):return False
        self.n+=1
        for i in range(4):
            self.m[i]=.9*self.m[i]+.1*g[i]
            self.v[i]=.999*self.v[i]+.001*g[i]*g[i]
            self.w[i]+=.008*(self.m[i]/(1-.9**self.n))/(np.sqrt(self.v[i]/(1-.999**self.n))+1e-8)
        return True
    def train_full(self,ss,aa,adv,ps,pa,padv,match):
        n=len(ss)
        g=[np.zeros_like(w) for w in self.w]
        for j in range(0,n,4096):
            s,a,b=ss[j:j+4096],aa[j:j+4096],adv[j:j+4096]
            p,x,h=self.probs(s,True)
            z=-p
            z[np.arange(len(a)),a]+=1
            z*=b[:,None]/n
            g[2]+=h.T@z;g[3]+=z.sum(0)
            u=(z@self.w[2].T)*(1-h*h)
            g[0]+=x.T@u;g[1]+=u.sum(0)
        suffix_norm=float(np.sqrt(sum(np.square(q.astype(np.float64)).sum() for q in g)))
        extra=[np.zeros_like(w) for w in self.w]
        for j in range(0,len(ps),4096):
            s,a,b=ps[j:j+4096],pa[j:j+4096],padv[j:j+4096]
            p,x,h=self.probs(s,True)
            z=-p
            z[np.arange(len(a)),a]+=1
            z*=b[:,None]/n
            extra[2]+=h.T@z;extra[3]+=z.sum(0)
            u=(z@self.w[2].T)*(1-h*h)
            extra[0]+=x.T@u;extra[1]+=u.sum(0)
        prefix_norm=float(np.sqrt(sum(np.square(q.astype(np.float64)).sum() for q in extra)))
        for k in range(4):g[k]+=extra[k]
        combined_norm=float(np.sqrt(sum(np.square(q.astype(np.float64)).sum() for q in g)))
        if match:
            if suffix_norm==0 or combined_norm==0:
                return False,(suffix_norm,prefix_norm,combined_norm)
            for k in range(4):g[k]*=suffix_norm/combined_norm
        if not any(np.any(q!=0) for q in g):return False,(suffix_norm,prefix_norm,combined_norm)
        self.n+=1
        for i in range(4):
            self.m[i]=.9*self.m[i]+.1*g[i]
            self.v[i]=.999*self.v[i]+.001*g[i]*g[i]
            self.w[i]+=.008*(self.m[i]/(1-.9**self.n))/(np.sqrt(self.v[i]/(1-.999**self.n))+1e-8)
        return True,(suffix_norm,prefix_norm,combined_norm)
    def digest(self):
        h=hashlib.sha256()
        for w in self.w+self.m+self.v:h.update(w.tobytes())
        h.update(str(self.n).encode());return h.hexdigest()
    def save(self,path):
        np.savez_compressed(path,**{f'w{i}':w for i,w in enumerate(self.w)})

class Reservoir:
    def __init__(self):self.data=defaultdict(list);self.seen=defaultdict(int)
    def put(self,root,state,prefix,rng):
        q=self.data[root]; self.seen[root]+=1
        if len(q)<256:q.append((state,prefix))
        else:
            i=rng.integers(self.seen[root])
            if i<256:q[i]=(state,prefix)

def sample(p,rng):
    c=np.cumsum(p,axis=1,dtype=np.float64)
    return (c<rng.random((len(p),1))*c[:,-1:]).sum(1)

def rollout(policies,roots,starts,prefixes,H,rng,mode='single',label=None):
    # All legal masks derived from the native graph, cap enforced every step.
    B=len(roots); S=np.full((H,B),-1,np.int32); AC=np.full((H,B),-1,np.int8)
    R=np.zeros((H,B),np.float32)
    state=starts.copy(); depth=np.array([len(p) for p in prefixes])
    won=np.zeros(B,bool); peak=L[state].astype(np.int16); escaped=LOW[state]>=0
    first=np.full(B,-1,np.int16)
    choice=rng.integers(len(policies),size=B) if mode=='episode' else np.zeros(B,np.int32)
    calls=0
    for h in range(H):
        idx=np.flatnonzero(~won & (h+depth<H))
        if not len(idx):break
        cur=state[idx]; S[h,idx]=cur
        if mode=='step':choice[idx]=rng.integers(len(policies),size=len(idx))
        probs=np.empty((len(idx),12),np.float32)
        for k,p in enumerate(policies):
            where=np.flatnonzero(choice[idx]==k)
            if len(where):
                probs[where]=p.probs(cur[where]);calls+=len(where)
        a=sample(probs,rng)
        assert np.all(T[cur,a]>=0)
        nxt=T[cur,a]; AC[h,idx]=a;state[idx]=nxt
        peak[idx]=np.maximum(peak[idx],L[nxt])
        first_cross=(first[idx]<0)&(L[nxt]>=11)
        first[idx[first_cross]]=h+depth[idx[first_cross]]+1
        escaped[idx]|=LOW[nxt]>=0
        done=L[nxt]==2
        won[idx[done]]=True; R[h,idx[done]]=1.
        if label=='shape': R[h,idx[~done]]=-np.minimum(L[nxt[~done]],10)/1000.
    # Fully independent replay of every verified successful trajectory.
    replay_moves=0
    for i in np.flatnonzero(won):
        tail=AC[:,i][AC[:,i]>=0].tolist()
        replay_moves+=len(prefixes[i])+len(tail)
        e=replay(ST[roots[i]],prefixes[i]+tail,CAP)
        assert length(e)==2 and e[0].lower()!=e[1].lower()
    return dict(S=S,AC=AC,R=R,won=won,peak=peak,escaped=escaped,first=first,calls=calls,state=state,replay_moves=replay_moves)

def evaluate(policies,task_bank,n,H,seed,mode='single',keep=False):
    rng=np.random.default_rng(seed)
    rows=[]
    for j,t in enumerate(task_bank):
        root=t['root']; roots=np.full(n,root,np.int32)
        r=rollout(policies,roots,roots.copy(),[[]]*n,H,rng,mode)
        q=dict(root=root,label=t['label'],split=t['split'],distance=t['distance'],won=int(r['won'].sum()),n=n,hit11=int((r['peak']>=11).sum()),escaped=int(r['escaped'].sum()),win_after11=int((r['won']&(r['peak']>=11)).sum()),calls=r['calls'],replay_moves=r['replay_moves'],first_cross_mean=float(r['first'][r['first']>=0].mean()) if np.any(r['first']>=0) else None)
        if keep:
            # Store first successful and first failed full action traces as compact evidence.
            for typ,mask in [('win',r['won']),('fail',~r['won'])]:
                idx=np.flatnonzero(mask)
                if len(idx):
                    q[typ+'_example']=r['AC'][:,idx[0]][r['AC'][:,idx[0]]>=0].tolist()
        rows.append(q)
    return rows

def adjust_advantage(adv,ret,active,arm,groups,group):
    if arm == 'std':
        for g in range(groups):
            sl=slice(g*group,(g+1)*group)
            v=ret[:,sl]
            pmean=v.mean(axis=1,keepdims=True)
            sd=np.sqrt(pmean*(1-pmean))
            np.divide(adv[:,sl],sd,out=adv[:,sl],where=sd>0)
    if arm == 'positive':
        np.maximum(adv,0,out=adv)
    if arm == 'episode':
        lengths=active.sum(axis=0)
        adv*=((lengths.mean()/np.maximum(lengths,1)).astype(np.float32))[None,:]
    return adv

class OutcomeBank:
    def __init__(self): self.stats={}
    def score(self,root,state,depth,u):
        key=(root,state,depth)
        if key not in self.stats:return 0.
        w,n,last=self.stats[key]; decay=.8**((u-last)/100)
        p=(w*decay+1)/(n*decay+2)
        return p*(1-p)
    def update(self,root,state,depth,u,wins,n):
        key=(root,state,depth);w,t,last=self.stats.get(key,(0.,0.,u));decay=.8**((u-last)/100)
        self.stats[key]=(w*decay+wins,t*decay+n,u)
    def select(self,root,q,anchor,u,rng):
        if rng.random()<.25:return anchor
        dep=len(q[anchor][1]);idx=[i for i,x in enumerate(q) if len(x[1])==dep]
        score=np.asarray([self.score(root,q[i][0],dep,u) for i in idx]);best=np.flatnonzero(score==score.max())
        return idx[int(rng.choice(best))]

def phase(policy,archive,seed,start,end,arm,H=64,groups=8,group=32,rng=None):
    if rng is None:rng=np.random.default_rng(seed+700003+start)
    roots_h=[t['root'] for t in BANK if t['split']=='train' and t['label']!='moderate']
    roots_m=[t['root'] for t in BANK if t['split']=='train' and t['label']=='moderate']
    totals=defaultdict(int); logs=[]; bank=OutcomeBank(); selection_rng=np.random.default_rng(seed+941003+start); seen=set(); ever_hit=set(); hist=np.zeros((H,3),dtype=np.int64)
    for u in range(start,end):
        # Deterministic shared task schedule regardless of outcomes or treatment.
        task_rng=np.random.default_rng(seed*100003+u)
        grp_roots=task_rng.choice(roots_h,groups//2).tolist()+task_rng.choice(roots_m,groups//2).tolist()
        roots=np.repeat(grp_roots,group).astype(np.int32)
        starts=roots.copy(); prefixes=[[] for _ in roots]; branched=np.zeros(groups,bool)
        if arm.startswith('branch') or arm.startswith('adaptive'):
            # Half of each difficulty class gets a root-conditioned random native snapshot.
            for g in [0,1,groups//2,groups//2+1]:
                root=grp_roots[g]; q=archive.data[root]
                if q:
                    anchor=int(rng.integers(len(q)))
                    if arm.startswith('adaptive'):anchor=bank.select(root,q,anchor,u,selection_rng)
                    s,pr=q[anchor]; starts[g*group:(g+1)*group]=s
                    prefixes[g*group:(g+1)*group]=[pr]*group;branched[g]=True
        r=rollout([policy],roots,starts,prefixes,H,rng,label=arm)
        S,AC,rew=r['S'],r['AC'],r['R']
        adv=np.zeros_like(rew)
        ret=np.cumsum(rew[::-1],axis=0)[::-1]
        for g in range(groups):
            sl=slice(g*group,(g+1)*group)
            v=ret[:,sl]
            # subtract per-start group mean across all episodes; no distance/length reward except shaped arm.
            adv[:,sl]=v-v.mean(axis=1,keepdims=True)
            if np.any(v[0]!=v[0,0]):totals['mixed_groups']+=1
            if branched[g]:
                i=g*group;root=int(roots[i]);state=int(starts[i]);dep=len(prefixes[i]);nwin=int(r['won'][sl].sum());key=(root,state,dep)
                if key in seen:totals['revisited_groups']+=1
                if nwin and key not in ever_hit:totals['newly_revived_states']+=1;ever_hit.add(key)
                seen.add(key);bank.update(root,state,dep,u,nwin,group);hist[dep]+=np.asarray([1,nwin,int(0<nwin<group)])
                totals['revival_mixed_groups']+=int(0<nwin<group)
        active=S>=0
        adv=adjust_advantage(adv,ret,active,arm,groups,group)
        if arm in ('branch-full','branch-full-norm','adaptive-full-norm'):
            ps=[];pa=[];pw=[]
            for i in np.flatnonzero(r['won']):
                v=float(adv[0,i])
                if not prefixes[i] or v<=0:continue
                state=int(roots[i])
                for action in prefixes[i]:
                    ps.append(state);pa.append(action);pw.append(v)
                    state=int(T[state,action]);assert state>=0
                assert state==starts[i]
                totals['reinforced_prefix_episodes']+=1
            totals['prefix_gradient_tokens']+=len(ps)
            updated,norms=policy.train_full(S[active],AC[active],adv[active],
                np.array(ps,dtype=np.int32),np.array(pa,dtype=np.int8),
                np.array(pw,dtype=np.float32),arm.endswith('full-norm'))
            for nm,val in zip(('suffix_norm_sum','prefix_norm_sum','combined_norm_sum'),norms):
                totals[nm]+=val
        else:
            updated=policy.train(S[active],AC[active],adv[active])
        totals['updates']+=int(updated); totals['padded_slots']+=H*len(roots); totals['active_calls']+=int(r['calls'])
        totals['successes']+=int(r['won'].sum());totals['replay_moves']+=r['replay_moves']
        totals['restored_prefix_moves']+=sum(map(len,prefixes));totals['primitive_proposal_calls']+=r['calls']
        isbranch=np.repeat(branched,group)
        totals['branch_episodes']+=int(isbranch.sum());totals['branch_success']+=int((isbranch&r['won']).sum())
        hard=np.arange(len(roots))<len(roots)//2
        totals['hard_root_success']+=int((hard&~isbranch&r['won']).sum())
        totals['moderate_root_success']+=int((~hard&~isbranch&r['won']).sum())
        # Archive uniformly-selected positive-depth snapshots from failed root episodes only.
        for i in np.flatnonzero(~r['won'] & ~isbranch):
            # one uniformly selected snapshot per failed root rollout; reservoir across such proposals.
            dep=int(rng.integers(1,H))
            if S[dep,i]>=0: archive.put(int(roots[i]),int(S[dep,i]),AC[:dep,i].tolist(),rng)
        if (u+1)%100==0:
            logs.append({'update':u+1,**totals})
    return dict(totals,unique_revival_states=len(seen),depth_histogram=hist.tolist()),logs

def worker(arg):
    seed,out,pre,post,H=arg
    start_time=time.monotonic()
    p=Policy(seed);ar=Reservoir()
    task_bank=BANK
    initial=evaluate([p],task_bank,64,H,seed+555)
    a,alog=phase(p,ar,seed,0,pre,'ordinary',H)
    fork=p.digest()
    middle=evaluate([p],task_bank,64,H,seed+555)
    result=dict(seed=seed,H=H,pre=pre,post=post,initial=initial,common=a,common_log=alog,fork=fork,middle=middle,arms={})
    p.save(out/f'seed{seed}-common.npz')
    for initial_arm in ['ordinary','branch','branch-full-norm','adaptive','adaptive-full-norm']:
        q=copy.deepcopy(p);r=copy.deepcopy(ar)
        assert q.digest()==fork
        arm=initial_arm+'-then-ordinary'
        rng=np.random.default_rng(seed+700003+pre)
        b,blog=phase(q,r,seed,pre,pre+600,initial_arm,H,rng=rng)
        switch_eval=evaluate([q],task_bank,256,H,seed+888,keep=True)
        switch_digest=q.digest()
        q.save(out/f'seed{seed}-{initial_arm}-switch.npz')
        result['arms'][initial_arm+'-switch']={'totals':b,'log':blog,'evaluation':switch_eval,'fork':fork,'final_digest':switch_digest}
        c,clog=phase(q,r,seed,pre+600,pre+post,'ordinary',H,rng=rng)
        fin=evaluate([q],task_bank,256,H,seed+888,keep=True)
        result['arms'][arm]={'totals':c,'log':clog,'evaluation':fin,'fork':switch_digest,'final_digest':q.digest()}
        q.save(out/f'seed{seed}-{arm}.npz')
        (out/f'seed{seed}.json').write_text(json.dumps(result,indent=2))
    result['elapsed']=time.monotonic()-start_time
    (out/f'seed{seed}.json').write_text(json.dumps(result,indent=2))
    return seed,result['elapsed']

def run_main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',type=Path,default=Path('results'));ap.add_argument('--workers',type=int,default=4)
    ap.add_argument('--pre',type=int,default=600);ap.add_argument('--post',type=int,default=900);ap.add_argument('--horizon',type=int,default=64)
    ap.add_argument('--seeds',type=int,nargs='+',default=[42,43,44,45]);ap.add_argument('--smoke',action='store_true')
    args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    global ST,T,L,F,BANK,LOW,CAP
    CAP=11;start=time.monotonic()
    ST,T,L=graph(CAP)
    BANK,D,LOW=make_bank(ST,T,L,CAP); F=encode(ST)
    ref=json.loads((Path(__file__).parent/"original_bank.json").read_text());assert hashlib.sha256(T.tobytes()).hexdigest()==ref["transition_sha256"] and BANK==ref["tasks"]
    rng=np.random.default_rng(76543)
    for i,a in zip(rng.integers(len(ST),size=10000),rng.integers(A,size=10000)):
        e=replay(ST[i],[int(a)],30)
        assert (T[i,a]<0)==(length(e)>CAP)
        if T[i,a]>=0:assert e==ST[T[i,a]]
    # Direct exhaustive check: all length-2 goals are signed-generator trivial.
    assert all(length(ST[i])==2 and ST[i][0].lower()!=ST[i][1].lower() for i in np.flatnonzero(L==2))
    # Entire cap10 identity component closure under all legal <=10 transitions.
    v=np.flatnonzero(LOW>=0)
    for a in range(A):
        q=T[v,a];good=(q>=0)&(L[np.maximum(q,0)]<=10)
        assert np.all(LOW[q[good]]>=0)
    (args.out/'bank.json').write_text(json.dumps({'cap':CAP,'size':len(ST),'goals':[list(map(bytes.decode,ST[i])) for i in np.flatnonzero(L==2)],'cap10_component_size':int((LOW>=0).sum()),'cap10_disconnected_length10':int(((L==10)&(LOW<0)).sum()),'tasks':BANK,'graph_build_seconds':time.monotonic()-start,'transition_sha256':hashlib.sha256(T.tobytes()).hexdigest(),'independent_transition_audit':10000},indent=2))
    uniform=Policy(0);uniform.w=[np.zeros_like(w) for w in uniform.w]
    (args.out/'uniform.json').write_text(json.dumps(evaluate([uniform],BANK,512,args.horizon,9212),indent=2))
    work=[(s,args.out,args.pre,args.post,args.horizon) for s in args.seeds]
    if args.workers==1:
        for a in work:print('completed',worker(a),flush=True)
    else:
        import multiprocessing as mp
        with ProcessPoolExecutor(args.workers,mp_context=mp.get_context('fork')) as ex:
            for res in ex.map(worker,work):print('completed',res,flush=True)

if __name__=='__main__':run_main()
