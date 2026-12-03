import json,math,hashlib,importlib.util,torch,numpy as np,time
from pathlib import Path
import run as r
old=r.r;HERE=Path(__file__).resolve().parent;BASE=HERE.parent/'latent_pilot'
torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
def scalar(f,p):
 y=np.empty_like(f)
 for i,row in enumerate(f):
  for j in range(len(row)):
   x=j
   for _ in range(p):x=int(row[x])
   y[i,j]=x
 return y
def label_cycle(f,p):
 a=np.empty_like(f);n=len(f);seen=np.zeros(n,bool)
 for j in range(n):
  if seen[j]:continue
  v=[];i=j
  while not seen[i]:seen[i]=1;v.append(i);i=int(f[i])
  assert i==j
  for k,i in enumerate(v):a[i]=v[(k+p)%len(v)]
 return a
def oracle(f,p):return np.asarray([label_cycle(a,p) for a in f])
def greedy_margin(z):
 n=len(z);out=np.full(n,-1,int);rr=np.arange(n);cc=np.arange(n)
 while len(rr):
  x=z[np.ix_(rr,cc)];i=x.argmax(1)
  if len(cc)==1:j=0
  else:
   vv=np.partition(x,-2,axis=1)[:,-2:];j=int((vv[:,-1]-vv[:,-2]).argmax())
  out[rr[j]]=cc[i[j]];rr=np.delete(rr,j);cc=np.delete(cc,i[j])
 return out
def collision_decode(z):
 n=len(z);a=z.argmax(-1);cnt=np.bincount(a,minlength=n);mask=cnt[a]!=1;rows=np.flatnonzero(mask);cols=np.flatnonzero(cnt!=1);assert len(rows)==len(cols)
 b=a.copy()
 if len(rows):b[rows]=cols[greedy_margin(z[np.ix_(rows,cols)])]
 assert len(np.unique(b))==n
 return b,mask
def source_model(variant,seed):
 m=r.Model(variant);m.load_state_dict(torch.load(HERE/f'{variant}-{seed}/final.pt',weights_only=True)['model']);m.eval();return m
def verify(m,folder,report):
 z=np.load(folder/'native.npz');counts=0
 for path in [folder/'native.npz',folder/'ood.npz']:
  if not path.exists():continue
  z=np.load(path)
  for k in [a[:-4] for a in z.files if a.endswith('_ids')]:
   if k=='cf' or k.endswith('-cf'):
    ids,f,g,y,yy,a,b=[z[k+'_'+x] for x in ('ids','f','g','y','yy','a','b')];n=f.shape[1];p=(n//2 if k=='cf' else int(k.split('-')[1]))
    assert np.array_equal(y,oracle(f,p)) and np.array_equal(yy,oracle(g,p))
    assert np.array_equal(a,old.pred(m,ids,f,p,torch.device('cpu'),bs=min(16,4096//n))) and np.array_equal(b,old.pred(m,ids,g,p,torch.device('cpu'),bs=min(16,4096//n)));counts+=y.size+yy.size
   else:
    ids,f,y,a=[z[k+'_'+x] for x in ('ids','f','y','pred')];n,p=map(int,k.split('-')[:2]);assert np.array_equal(y,oracle(f,p));assert np.array_equal(a,old.pred(m,ids,f,p,torch.device('cpu'),bs=min(16,4096//n)));counts+=y.size
    if k+'_trace'in z.files:
     tr=old.pred(m,ids,f,p,torch.device('cpu'),bs=min(16,4096//n),trace=True);assert np.array_equal(tr,z[k+'_trace'])
 return counts
def train_digest(seed):
 # Same original exact source stream, original baseline summary hash.
 z,cf=old.sets();exclude=set()
 for k,(ids,f,y) in z.items():exclude.update(old.digest(ids,f,int(k.split('-')[1])))
 for f in [cf[1],cf[2]]:exclude.update(old.digest(cf[0],f,8))
 rng=np.random.default_rng(18000+seed);hh=hashlib.sha256()
 for u in range(6000):
  n=int(rng.choice((8,16)));p=int(rng.choice((1,2,4,8)));ids,f,y=old.gen(rng,old.B,n,p);hs=old.digest(ids,f,p)
  while set(hs)&exclude:ids,f,y=old.gen(rng,old.B,n,p);hs=old.digest(ids,f,p)
  hh.update(b''.join(hs))
 return hh.hexdigest()
@torch.no_grad()
def diagnostic(m,n,p):
 key=f'{n}-{p}-cycle';ids,f,y=old.bank(n,p,'cycle',128,971101+100*n+p);T=int(math.log2(p));all_raw=[];all_corrected=[];all_masks=[];payload=[];prior=[];fresh=[]
 for j in range(0,len(ids),min(8,4096//n)):
  I=ids[j:j+min(8,4096//n)];F=f[j:j+len(I)];x=torch.from_numpy(old.xbits(I,F));keybits=x[...,:old.K];keys=m.key(keybits);h=m.e(x);pay=x[...,old.K:];ps=[];rs=[];cs=[];masks=[]
  for t in range(T+1):
   logits=m.logits(h,keys).numpy();a=logits.argmax(-1);pairs=[collision_decode(s) for s in logits];b=np.asarray([z[0] for z in pairs]);mask=np.asarray([z[1] for z in pairs])
   rs.append(a);cs.append(b);masks.append(mask);ps.append(pay.numpy())
   if t==T:break
   if n==64 and p==16 and t==3:
    # Own prior output only. Compare exactly same learned 1-step operator with fresh raw encoding.
    prior.append(a);z=m(torch.from_numpy(old.xbits(I,a)),1).argmax(-1).numpy();fresh.append(z)
   pay=m.write(m.block(h,keys));inp=torch.cat((keybits,pay),dim=-1);h=(m.e if m.variant=='tied' else m.loop_e)(inp)
  all_raw.append(np.stack(rs,1));all_corrected.append(np.stack(cs,1));all_masks.append(np.stack(masks,1));payload.append(np.stack(ps,1))
 raw=np.concatenate(all_raw);cor=np.concatenate(all_corrected);mask=np.concatenate(all_masks);pay=np.concatenate(payload);assert np.array_equal(raw[:,-1],old.pred(m,ids,f,p,torch.device('cpu'),bs=min(16,4096//n)))
 truth=np.stack([oracle(f,2**t) for t in range(T+1)],1);out=[]
 for t in range(T+1):
  a=raw[:,t];b=cor[:,t];y=truth[:,t];g=a==y;c=b==y;bit=old.xbits(ids,a)[...,old.K:];v=pay[:,t];cos=(bit*v).sum(-1)/(np.linalg.norm(bit,axis=-1)*np.linalg.norm(v,axis=-1)+1e-12)
  row=dict(power=2**t,native_whole=int(g.all(1).sum()),native_nodes=int(g.sum()),collision_corrected_whole=int(c.all(1).sum()),collision_corrected_nodes=int(c.sum()),wrong_unique=int((~g&~mask[:,t]).sum()),wrong_total=int((~g).sum()),collision_rows=int(mask[:,t].sum()),payload_rms=float(np.sqrt((v**2).mean())),payload_own_bit_cos_mean=float(cos.mean()),payload_own_bit_sign_agreement=float((np.sign(v)==np.sign(bit)).mean()))
  out.append(row)
 rec=dict(stages=out)
 arr=dict(ids=ids,f=f,truth=truth,raw=raw,corrected=cor,collision_mask=mask,payload_first8=pay[:8])
 if prior:
  a=np.concatenate(prior);b=np.concatenate(fresh);ok=(a==truth[:,3]).all(1);gg=(b==truth[:,4]).all(1);ng=(raw[:,4]==truth[:,4]).all(1)
  rec['fresh_own_previous']=dict(prev_exact=int(ok.sum()),native_next_exact_on_prev=int((ng&ok).sum()),fresh_next_exact_on_prev=int((gg&ok).sum()),fresh_all=int(gg.sum()))
  arr['fresh_own_previous']=b
 return rec,arr
def main():
 reports={};raw={};digests={s:train_digest(s) for s in (42,43)}
 for seed in (42,43):
  for variant in ('tied','untied'):
   name=f'{variant}-{seed}';folder=HERE/name;report=json.loads((folder/'report.json').read_text());m=source_model(variant,seed)
   assert old.sh(m)==report["final_hash"]
   assert report['training_identity_sha']==digests[seed]==json.loads((BASE/f'static-key-{seed}/report.json').read_text())['training_identity_sha']
   assert (folder/'initial_base_sha.txt').read_text().strip()==(BASE/f'static-key-{seed}/initial_sha.txt').read_text().strip()
   n=verify(m,folder,report);item=dict(all_native_ood_labels_and_predictions_verified=n,train_sha=digests[seed],initial_base_sha_matches=True)
   if report['qualified']:
    item['diagnostic']={}
    for n,p in [(64,16),(256,128)]:
     rec,arr=diagnostic(m,n,p);item['diagnostic'][f'{n}-{p}']=rec
     for k,v in arr.items():raw[f'{name}-{n}-{p}_{k}']=v
   reports[name]=item
   print(name,item.get('diagnostic'),flush=True)
 # Re-use exact bank generator with old strong native models; independent input and metrics all recorded.
 base={}
 for name in ('static-key-42','static-key-43','dynamic-key-42'):
  m=old.Model(name.rsplit('-',1)[0]);m.load_state_dict(torch.load(BASE/name/'final.pt',weights_only=True)['model']);m.eval();tmp={};a=r.evaluate_scale(m,tmp);base[name]=a
  for k,v in tmp.items():raw[name+'_samebank_'+k]=v
 (HERE/'audit.json').write_text(json.dumps(dict(models=reports,old_samebank=base),indent=2)+'\n');np.savez_compressed(HERE/'audit_raw.npz',**raw)
 print('full native replay and old samebank baseline verified')
if __name__=='__main__':main()
