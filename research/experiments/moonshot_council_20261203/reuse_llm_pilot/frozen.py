import argparse, json,random,re,time,hashlib,sys,os
from pathlib import Path
import numpy as np
import torch
from transformers import GPT2Config
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'ut_published_composition'))
from upstream.gpt_utils_extrapolation import RecurrentGPT2Block, load_vocab

def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return h.hexdigest()

def parse(s,vocab):return [vocab[t] for t in re.findall(r'<[^>]+>',s)]

def data(a,vocab):
 rows=json.loads((a/'train.json').read_text());known={tuple(parse(r['input_text'],vocab)) for r in rows}
 es=[vocab[f'<e_{i}>'] for i in range(200)];rs=[vocab[f'<r_{i}>'] for i in range(10)]
 transition={}
 for r in rows:
  if r['type']!='atomic':continue
  e,rel=parse(r['input_text'],vocab);v=parse(r['target_text'],vocab)[-2];transition[e,rel]=v
 assert len(transition)==2000
 inverse={(v,r):e for (e,r),v in transition.items()};assert len(inverse)==2000
 assert all(set(transition[e,r] for e in es)==set(es) for r in rs)
 def run(e,s):
  for r in s:e=transition[e,r]
  return e
 def start(m,s):
  for r in reversed(s):m=inverse[m,r]
  return m
 rng=random.Random(91512);fam=[];seen=set()
 for length in (4,8):
  while len([x for x in fam if x['length']==length])<24:
   m=rng.choice(es);p=[rng.choices(rs,k=length) for _ in range(2)]
   if p[0]==p[1]:continue
   starts=[start(m,s) for s in p];assert all(run(e,s)==m for e,s in zip(starts,p))
   s1=rng.choices(rs,k=length);s2=s1.copy();idx=rng.randrange(length);s2[idx]=rng.choice([r for r in rs if r!=s1[idx]])
   y=[run(m,u) for u in (s1,s2)]
   if y[0]==y[1]:continue
   queries=[tuple([e,*pref,*s]) for e,pref in zip(starts,p) for s in (s1,s2)]
   if any(k in known or k in seen for k in queries):continue
   seen.update(queries)
   fam.append(dict(id=len(fam),length=length,intermediate=m,starts=starts,prefix=p,suffix=[s1,s2],target=y,
      changed_suffix_index=idx,prefix_train_overlap=[tuple([e,*seq]) in known for e,seq in zip(starts,p)],
      suffix_train_overlap=[tuple([m,*seq]) in known for seq in (s1,s2)]))
 official=[]
 for r in json.loads((a/'test_small.json').read_text()):
  if r['type']=='12hop_test':
   x=parse(r['input_text'],vocab);y=parse(r['target_text'],vocab)[-2];assert run(x[0],x[1:])==y;official.append((x,y))
 assert len(official)==50
 return fam,transition,official,es,rs

def model_load(a,device):
 vocab,V=load_vocab(a/'vocab.json')
 config=GPT2Config(vocab_size=V,n_positions=50,n_ctx=50,n_embd=768,n_layer=4,n_head=12,embd_pdrop=0.,_attn_implementation='eager')
 m=RecurrentGPT2Block(config,1,positional_embedding_type='none',input_injection=False)
 ck=torch.load(a/'checkpoint_epoch_5019.pt',map_location='cpu',weights_only=True);sd={k.removeprefix('_orig_mod.'):v for k,v in ck['model_state_dict'].items()}
 m.load_state_dict(sd,strict=True);del ck,sd
 return m.to(device).eval(),vocab

def fwd(model,rows,steps,device,injection=None):
 ids=torch.tensor([r+[0]*(50-len(r)) for r in rows],device=device)
 mask=(ids!=0).long();model.num_iterations=steps
 records=[];vectors=[]
 def read(block,inp,out):
  h=out[0];records.append(model.lm_head(model.ln_f(h))[:,-1,:]);vectors.append(h[:,-1,:])
 handle=model.blocks[-1].register_forward_hook(read)
 hook=None
 if injection is not None:
  def inject(module,inp,out):
   x=out.clone();x[:,0]=injection.to(x.dtype);return x
  hook=model.token_embedding.register_forward_hook(inject)
 try:z=model(input_ids=ids,attention_mask=mask).logits[:,-1,:]
 finally:
  handle.remove()
  if hook:hook.remove()
 assert len(records)==steps and torch.equal(z,records[-1])
 return torch.stack(records,dim=1),torch.stack(vectors,dim=1)

def summarize(z,y):
 target=torch.tensor(y,device=z.device)
 pr=z.softmax(-1);pred=pr.argmax(-1)
 return dict(pred=pred.cpu().tolist(),correct_prob=pr.gather(-1,target[:,None,None].expand(-1,pr.shape[1],1)).squeeze(-1).cpu().tolist(),confidence=pr.amax(-1).cpu().tolist())

@torch.no_grad()
def main():
 p=argparse.ArgumentParser();p.add_argument('--artifacts',required=True);p.add_argument('--out',required=True);p.add_argument('--device',default='mps');q=p.parse_args();a=Path(q.artifacts);out=Path(q.out)
 torch.manual_seed(91513);torch.set_num_threads(4);st=time.monotonic();m,vocab=model_load(a,q.device)
 fam,tr,official,es,rs=data(a,vocab)
 meta=dict(device=q.device,torch=torch.__version__,params=sum(p.numel() for p in m.parameters()),artifact={'checkpoint':sha(a/'checkpoint_epoch_5019.pt'),'train':sha(a/'train.json'),'vocab':sha(a/'vocab.json')})
 result=dict(metadata=meta,families=fam,native_gate=[],batches=[])
 for i in range(0,len(official),8):
  xs,ys=zip(*official[i:i+8]);z,h=fwd(m,list(xs),8,q.device);res=summarize(z,list(ys));res['target']=list(ys);result['native_gate'].append(res)
 count=sum(p[-1]==y for b in result['native_gate'] for p,y in zip(b['pred'],b['target']));result['gate']=count
 print('gate',count,'/50',time.monotonic()-st,flush=True);out.write_text(json.dumps(result)+'\n')
 if count<40:return
 E=m.token_embedding.weight.detach();mean_norm=E[es].norm(dim=-1).mean()
 vectors=[]
 for offset in range(0,len(fam),4):
  cur=fam[offset:offset+4];prefixes=[];mids=[];suffixes=[];ys=[];full=[];fids=[];pi=[]
  for f in cur:
   for k,(e,seq) in enumerate(zip(f['starts'],f['prefix'])):
    ix=len(prefixes);prefixes.append([e,*seq]);mids.append(f['intermediate'])
    for j,s in enumerate(f['suffix']):
     full.append([e,*seq,*s]);suffixes.append(s);ys.append(f['target'][j]);fids.append([f['id'],k,j]);pi.append(ix)
  z,h=fwd(m,prefixes,8,q.device);last=h[:,-1,:];arg=z[:,-1,:].argmax(-1);soft=z[:,-1,:].softmax(-1)@E
  ln=m.ln_f(last)
  def norm(v):return v/(v.norm(dim=-1,keepdim=True)+1e-12)*mean_norm
  pi_t=torch.tensor(pi,device=q.device);pids=arg[pi_t].cpu().tolist();midids=[mids[i] for i in pi]
  result_batch=dict(ids=fids,target=ys,prefix_map=pi,prefixes=prefixes,mids=mids,prefix=summarize(z,mids),
       norm=dict(raw=last.norm(dim=-1).cpu().tolist(),ln=ln.norm(dim=-1).cpu().tolist(),soft=soft.norm(dim=-1).cpu().tolist(),mean_embedding=float(mean_norm)))
  controls={'hard':(pids,None),'oracle_mid':(midids,None),'raw':([es[0]]*len(pi),last[pi_t]),
    'norm_raw':([es[0]]*len(pi),norm(last)[pi_t]),'norm_ln':([es[0]]*len(pi),norm(ln)[pi_t]),
    'soft':([es[0]]*len(pi),soft[pi_t]),'norm_soft':([es[0]]*len(pi),norm(soft)[pi_t])}
  for name,(starts,inject) in controls.items():
   prompt=[[s,*suffix] for s,suffix in zip(starts,suffixes)]
   t,hh=fwd(m,prompt,8,q.device,inject);result_batch[name]=summarize(t,ys)
  t,hh=fwd(m,full,16,q.device);result_batch['full']=summarize(t,ys)
  wrong_sem=[]
  for e,s in zip(pids,suffixes):
   if e not in es:wrong_sem.append(None);continue
   for r in s:e=tr[e,r]
   wrong_sem.append(e)
  result_batch['exact_hard_suffix_target']=wrong_sem
  vectors.append(last.cpu().numpy());result['batches'].append(result_batch)
  print('families',offset,'/',len(fam),'elapsed',time.monotonic()-st,flush=True);out.write_text(json.dumps(result)+'\n')
 np.savez_compressed(out.parent/'prefix_vectors.npz',vectors=np.concatenate(vectors));result['metadata']['seconds']=time.monotonic()-st
 out.write_text(json.dumps(result,separators=(',',':'))+'\n')
if __name__=='__main__':main()
