from pathlib import Path
import torch,torch.nn.functional as F,numpy as np,hashlib,json,time,itertools
torch.set_num_threads(4)
torch.set_grad_enabled(False)
R=Path('/tmp/eqcliff-research');P=Path(__file__).resolve().parent;N=6
ck=R/'models/6FC_latest_policy.pt';w=torch.load(ck,map_location='cpu',weights_only=True)
assert all(isinstance(v,torch.Tensor) and v.dtype==torch.float32 and torch.isfinite(v).all() for v in w.values())
D=w['block_encoder.1.weight'].shape[0];assert D==128
def linear(x,key):return F.linear(x,w[key+'.weight'],w[key+'.bias'])
def norm(x,key):return F.layer_norm(x,(x.shape[-1],),w[key+'.weight'],w[key+'.bias'])
def mlp(x,key):return F.gelu(linear(F.gelu(linear(norm(x,key+'.0'),key+'.1')),key+'.3'))
def head(x,key):
 for j in (0,2):x=F.gelu(linear(x,key+'.'+str(j)))
 return linear(x,key+'.4')
def cat(*a):return torch.cat(a,-1)
idx=torch.arange(N);diag=torch.eye(N).unsqueeze(-1);edge=1-diag
s=torch.arange(32);bits=torch.stack([(s>>j)&1 for j in range(4)],-1).float();det=((bits[:,0]*bits[:,3]+bits[:,1]*bits[:,2])%2).unsqueeze(-1);nz=bits.any(-1,keepdim=True).float();flag=(s>>4).float().unsqueeze(-1)
lookup=mlp(cat(bits,nz-det,det,flag,1-flag),'block_encoder')
q=torch.cat((idx,idx));qt=F.one_hot(torch.cat((torch.zeros(N,dtype=torch.long),torch.ones(N,dtype=torch.long))),2).float();pairs=list(itertools.combinations(range(N),2));aa,bb=torch.tensor(pairs).T
if w['cz_head.0.weight'].shape[1]==6*D+1:
 w['cz_head.0.bias']=w['cz_head.0.bias']+w['cz_head.0.weight'][:,-1];w['cz_head.0.weight']=w['cz_head.0.weight'][:,:-1]
def forward(X):
 x=torch.from_numpy(X.astype(np.float32));B=len(x);b=x.reshape(B,2,N,2,N).permute(0,2,4,1,3).reshape(B,N,N,4)
 di=(diag[...,0].long()<<4).unsqueeze(0);bid=(b.long()*torch.tensor([1,2,4,8])).sum(-1)+di;e=lookup[bid]
 nz=b.any(-1,keepdim=True).float();r2=((b[...,0]*b[...,3]+b[...,1]*b[...,2])%2).unsqueeze(-1);db=b[:,idx,idx];de=e[:,idx,idx];dr=cat(nz[:,idx,idx]-r2[:,idx,idx],r2[:,idx,idx]);isid=(db==torch.tensor([1,0,0,1])).all(-1,keepdim=True).float()
 rn=nz.mean(2);cn=nz.mean(1);rr2=r2.mean(2);cr2=r2.mean(1)
 progress=cat(isid,rn,cn,rn-rr2,rr2,cn-cr2,cr2,(nz*edge).sum(2)/(N-1),(nz*edge).sum(1)/(N-1))
 # Eager architecture as published
 h=mlp(cat(e.mean(2),e.max(2).values,e.mean(1),e.max(1).values,de,progress,dr),'node_encoder')
 for layer in range(2):
  msg=mlp(cat(h[:,:,None,:].expand(-1,-1,N,-1),h[:,None,:,:].expand(-1,N,-1,-1),e,e.transpose(1,2),edge[None].expand(B,-1,-1,-1)),f'message_mlps.{layer}')
  upd=mlp(cat(h,msg.mean(2),msg.max(2).values,progress),f'update_mlps.{layer}')
  h=norm(h+upd,f'update_norms.{layer}')
 pm=progress.mean(1);gs=cat(h.mean(1),h.max(1).values,h.std(1,unbiased=False),pm[:,:3],pm[:,7:9],dr.mean(1));gg=F.gelu(linear(norm(gs,'global_encoder.0'),'global_encoder.1'))
 local=head(cat(h[:,q],de[:,q],gg[:,None,:].expand(-1,2*N,-1),progress[:,q],dr[:,q],qt[None].expand(B,-1,-1)),'local_head').squeeze(-1)
 h1=h[:,aa];h2=h[:,bb];e1=e[:,aa,bb];e2=e[:,bb,aa]
 cz=head(cat(h1+h2,h1*h2,(h1-h2).abs(),e1+e2,e1*e2,gg[:,None,:].expand(-1,len(pairs),-1)),'cz_head').squeeze(-1)
 return cat(local,cz).numpy()
I=np.eye(2*N,dtype=np.uint8);O=np.concatenate((I[N:],I[:N]),0)
ACT=[('h',i,-1) for i in range(N)]+[('s',i,-1) for i in range(N)]+[('cz',i,j) for i,j in pairs]
def gate(a):
 kind,i,j=ACT[a];g=I.copy()
 if kind=='h':g[:,[i,N+i]]=g[:,[N+i,i]]
 elif kind=='s':g[i,N+i]=1
 else:g[i,N+j]=g[j,N+i]=1
 return g
G=np.stack([gate(a) for a in range(len(ACT))]);assert np.all((G@G)%2==I)
def prod(seq):
 m=I.copy()
 for a in seq:m=m@G[a]%2
 return m
def inv(m):return O@m.T@O%2
def valid(m):return np.array_equal(m.T@O@m%2,O)
def local_context(rng):
 # Complete 6 single-qubit phase-free transformations, uniformly independent on each qubit.
 seq=[]
 for i in range(N):
  opts=[[],[i],[N+i],[i,N+i],[N+i,i],[i,N+i,i]]
  assert len({prod(s).tobytes() for s in opts})==6
  seq+=opts[rng.integers(6)]
 return seq
if __name__=='__main__':
 d=np.load(R/'data/1003_tableaus/paper_dataset_tableaus.npz',allow_pickle=False);rng=np.random.default_rng(178438)
 ids=np.sort(rng.choice(1003,64,replace=False));tar=d['targets'][ids].astype(np.uint8);cost=d['true_optimal_costs'][ids]
 assert all(valid(x) for x in tar)
 # Independent equivariance check on fixed permutation; check logits permuted to original action names.
 perm=np.array([2,5,0,3,1,4]);idxp=np.r_[perm,perm+N];p=forward(tar[:4]);pp=forward(tar[:4][:,idxp][:,:,idxp])
 aperm=[]
 for kind,i,j in ACT:
  if kind=='cz':j0,j1=sorted([int(perm[i]),int(perm[j])]);aperm.append(ACT.index((kind,j0,j1)))
  else:aperm.append(ACT.index((kind,int(perm[i]),-1)))
 err=float(np.max(np.abs(p[:,aperm]-pp)));assert err<.001,err
 print('equivariance check',err,flush=True)
 out={};now=time.monotonic()
 def run(mode,arms):
  rec=[]
  for arm in range(arms):
   roots=[];ctx=[]
   inverse=mode=='baseline' and arm==1 or mode=='temp4' and arm%2==1
   for t in tar:
    if mode=='local':
     ls,rs=local_context(rng),local_context(rng);roots.append(prod(ls)@t@prod(rs)%2);ctx.append((ls,rs))
    else:roots.append(inv(t) if inverse else t);ctx.append(([],[]))
   roots=np.asarray(roots,np.uint8);s=roots.copy();done=np.all(s==I,axis=(1,2));seq=[[] for _ in s];calls=0
   for tick in range(512):
    ii=np.flatnonzero(~done)
    if not len(ii):break
    if time.monotonic()-now>300:raise TimeoutError("registered 5 minute cap")
    z=forward(s[ii]);calls+=len(ii)
    if mode=='temp4':
     z=z.astype('d')/4;p=np.exp(z-z.max(1,keepdims=True));p/=p.sum(1,keepdims=True);a=(rng.random(len(ii))[:,None]>p.cumsum(1)).sum(1).clip(0,len(ACT)-1)
    else:a=z.argmax(1)
    s[ii]=s[ii]@G[a]%2
    for k,act in zip(ii,a):seq[k].append(int(act))
    done[ii]=np.all(s[ii]==I,axis=(1,2))
   rr=[]
   for j,(root,actions) in enumerate(zip(roots,seq)):
    if done[j]:
     assert np.array_equal(root@prod(actions)%2,I)
     if inverse: orig=actions[::-1]
     elif mode=='local':orig=ctx[j][1]+actions+ctx[j][0]
     else:orig=actions
     assert np.array_equal(tar[j]@prod(orig)%2,I)
     cz=sum(x>=2*N for x in orig);assert cz>=cost[j], (ids[j],cz,cost[j])
    else:orig=None;cz=None
    rr.append(dict(id=int(ids[j]),name=str(d['names'][ids[j]]),reference=int(cost[j]),solved=bool(done[j]),cz=cz,actions=actions,original_actions=orig,context=ctx[j],inverse=bool(inverse)))
   rec.append(dict(arm=arm,calls=int(calls),seconds=time.monotonic()-now,rows=rr))
   print(mode,arm,'solved',sum(done),'exact',sum(r['cz']==r['reference'] for r in rr),'calls',calls,'seconds',time.monotonic()-now,flush=True)
  return rec
 out['baseline']=run('baseline',2);out['local']=run('local',6);out['temp4']=run('temp4',6)
 def summarize(arm):
  best=[min([a['rows'][j]['cz'] for a in arm if a['rows'][j]['solved']],default=999) for j in range(len(ids))]
  return dict(exact=int((np.array(best)==cost).sum()),solved=int((np.array(best)<999).sum()),best=best,calls=sum(a['calls'] for a in arm))
 out['summaries']={'baseline':summarize(out['baseline']),'baseline_local':summarize(out['baseline']+out['local']),'baseline_temp4':summarize(out['baseline']+out['temp4'])};out['equivariance_error']=err;out['sha256']=hashlib.sha256(ck.read_bytes()).hexdigest();print(out['summaries']);(P/'eqcliff.json').write_text(json.dumps(out,indent=2))
