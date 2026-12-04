import argparse,collections,json,pathlib,random,sys,time
import torch
P=pathlib.Path(__file__).resolve();sys.path.insert(0,str(P.parents[1]/'moonshot_council_20261203/reuse_llm_pilot'))
from frozen import sha,parse,model_load
EXPECTED={'checkpoint_epoch_5019.pt':'6d27c776e7e3a1b94ba6acdef573ea5bbfa3e22225211789809a28f969b23794','train.json':'7f56438ed63fdd66761848607c283a1f534815300896c466cb1d249858205aef','vocab.json':'54beefa3f1d310ad96376c80f2bbfbc689703d42188e41d211a1bafa416cbd93'}

def run(a,initial,prior,out,device):
 st=time.time();torch.set_num_threads(4);torch.manual_seed(601251);assert {k:sha(a/k) for k in EXPECTED}==EXPECTED;source=P.parents[1]/'ut_published_composition/upstream/gpt_utils_extrapolation.py';assert sha(source)=='9d5685234dcf6961030dbe9c3955f4b6d03135b8a892792ba186f66c4e655d9a';base=json.loads(initial.read_text());p=json.loads(prior.read_text());m,v=model_load(a,device);m.eval();m.requires_grad_(False);E=m.token_embedding.weight.detach();work=collections.Counter();res={'initial_sha':sha(initial),'prior_sha':sha(prior),'hashes':EXPECTED,'device':device,'fit':{},'panels':{}}
 def save():res['elapsed']=time.time()-st;res['work']=dict(work);out.write_text(json.dumps(res,indent=2))
 def fwd(rows,T,emb=None,mode='native'):
  ids=torch.tensor([list(r)+[0]*(50-len(r)) for r in rows],device=device);mask=(ids!=0).long();m.num_iterations=T;read=[];hidden=[]
  def hook(mod,inp,o):h=o[0];read.append(m.lm_head(m.ln_f(h))[:,-1,:]);hidden.append(h[:,-1,:]);return o
  h=m.blocks[-1].register_forward_hook(hook);h2=None
  if emb is not None:
   def inj(mod,inp,o):z=o.clone();z[:,0]=emb;return z
   h2=m.token_embedding.register_forward_hook(inj)
  try:z=m(input_ids=ids,attention_mask=mask).logits[:,-1,:]
  finally:h.remove();h2.remove() if h2 is not None else None
  assert len(read)==T and torch.equal(z,read[-1]);work[mode]+=len(rows)*50*4*T;return torch.stack(read,1),torch.stack(hidden,1)
 def normed(x,n):return x/(x.norm(dim=-1,keepdim=True)+1e-12)*n
 def score(z,g):pr=z.softmax(-1);y=torch.tensor(g,device=device);return {'pred':pr.argmax(-1).cpu().tolist(),'p':pr.gather(-1,y[:,None,None].expand(-1,z.shape[1],1)).squeeze(-1).cpu().tolist(),'gold':g}
 rng=random.Random(601250);train=json.loads((a/'train.json').read_text());known={tuple(parse(r['input_text'],v)) for r in train};tr={}
 for r in train:
  if r['type']=='atomic':e,s=parse(r['input_text'],v);tr[e,s]=parse(r['target_text'],v)[-2]
 assert len(tr)==2000;inv={(y,s):e for(e,s),y in tr.items()};assert len(inv)==2000
 es=[v[f'<e_{i}>'] for i in range(200)];rs=[v[f'<r_{i}>'] for i in range(10)]
 def apply(e,seq):
  for s in seq:e=tr[e,s]
  return e
 def start(e,seq):
  for s in reversed(seq):e=inv[e,s]
  return e
 banned={tuple(x) for q in base['panels'].values() for r in q['rows'] for x in r['prefix']};banned.update(tuple(x) for x in p['fits']['8']['train_ids']);prev=json.loads((P.parents[1]/'moonshot_council_20261203/reuse_llm_pilot/raw.json').read_text())
 for r in prev['families']:
  banned.update(tuple([e,*q]) for e,q in zip(r['starts'],r['prefix']))
  known.update(tuple([e,*q,*s]) for e,q in zip(r['starts'],r['prefix']) for s in r['suffix'])
 for q in base['panels'].values():
  for r in q['rows']:known.update(tuple(x) for x in r['rows'])
 panels={}
 for S in [3,4]:
  fam=[]
  while len(fam)<20:
   mid=rng.choice(es);prefs=[rng.choices(rs,k=8) for _ in [0,1]];starts=[start(mid,s) for s in prefs];first=[[e,*q] for e,q in zip(starts,prefs)]
   if first[0]==first[1] or any(tuple(x) in banned for x in first):continue
   middle=[rng.choices(rs,k=8) for _ in range(S-2)];sa=rng.choices(rs,k=8);sb=sa.copy();j=rng.randrange(8);sb[j]=rng.choice([r for r in rs if r!=sa[j]]);m0=mid
   for q in middle:m0=apply(m0,q)
   if apply(m0,sa)==apply(m0,sb):continue
   full=[];seqs=[];targets=[]
   for e,q in zip(starts,prefs):
    for s in [sa,sb]:
     seg=[q,*middle,s];ys=[];cur=e
     for t in seg:cur=apply(cur,t);ys.append(cur)
     seqs.append(seg);targets.append(ys);full.append([e,*sum(seg,[])])
   if len(set(map(tuple,full)))!=4 or any(tuple(x) in known for x in full):continue
   known.update(map(tuple,full));banned.update(map(tuple,first));fam.append({'full':full,'start':[starts[0],starts[0],starts[1],starts[1]],'segments':seqs,'targets':targets,'mid':mid})
  panels[S]=fam
 with torch.no_grad():
  phase=torch.tensor(p['fits']['8']['phase'],device=device);align=torch.tensor(p['fits']['8']['alignment'],device=device);fit=p['fits']['8']['train_ids'];hh2=[];hh8=[];ee=[]
  for i in range(0,96,24):z,h=fwd(fit[i:i+24],8,mode='fit_diagnostic');hh2.append(h[:,1]);hh8.append(h[:,-1]);ee.append(E[z[:,-1].argmax(-1)])
  hh2=torch.cat(hh2);hh8=torch.cat(hh8);ee=torch.cat(ee);pdelta=(hh2-hh8).mean(0);adelta=(ee-hh8).mean(0);err=[float((pdelta-phase).abs().max()),float((adelta-align).abs().max())];assert max(err)<=1e-3,err
  const=float(ee.norm(dim=-1).mean());center=align-ee.mean(0);gen=torch.Generator(device='cpu').manual_seed(601252);randp=normed(torch.randn(phase.shape,generator=gen).to(device),float(phase.norm()));randa=normed(torch.randn(align.shape,generator=gen).to(device),float(align.norm()));res['fit']={'train_ids':fit,'phase':phase.cpu().tolist(),'alignment':align.cpu().tolist(),'center':center.cpu().tolist(),'constant_norm':const,'random_phase':randp.cpu().tolist(),'random_alignment':randa.cpu().tolist(),'replay_max_abs':err};save()
  for S,fam in panels.items():
   res['panels'][S]={'families':fam,'batches':[]};
   for off in range(0,len(fam),4):
    cur=fam[off:off+4];full=[x for f in cur for x in f['full']];starts=[e for f in cur for e in f['start']];seg=[x for f in cur for x in f['segments']];target=[x for f in cur for x in f['targets']];g=[x[-1] for x in target];zz,hh=fwd(full,8*S,mode='direct');record={'index':off,'targets':target,'direct':score(zz,g),'arms':{}};first=[[e,*q[0]] for e,q in zip(starts,seg)];z0,h0=fwd(first,8,mode='first_shared');g0=[x[0] for x in target];record['first']=score(z0,g0)
    for arm in ['hard','soft','raw','norm_raw_const','phase_const','phase_random_const','align_raw','align_const','center_const','align_random_const','align_argnorm']:
     z,h=z0,h0;rec=[record['first']]
     for k in range(1,S):
      raw=h[:,-1];arg=z[:,-1].argmax(-1);embed=None
      if arm=='hard':rows=[[int(e),*q[k]] for e,q in zip(arg,seg)]
      else:
       rows=[[1,*q[k]] for q in seg]
       if arm=='soft':embed=z[:,-1].softmax(-1)@E
       elif arm=='raw':embed=raw
       elif arm=='norm_raw_const':embed=normed(raw,const)
       elif arm=='phase_const':embed=normed(raw+phase,const)
       elif arm=='phase_random_const':embed=normed(raw+randp,const)
       elif arm=='align_raw':embed=raw+align
       elif arm=='align_const':embed=normed(raw+align,const)
       elif arm=='center_const':embed=normed(raw+center,const)
       elif arm=='align_random_const':embed=normed(raw+randa,const)
       elif arm=='align_argnorm':embed=normed(raw+align,E[arg].norm(dim=-1,keepdim=True))
       else:raise ValueError(arm)
      z,h=fwd(rows,8,embed,mode=arm);rec.append(score(z,[x[k] for x in target]))
     record['arms'][arm]=rec
    res['panels'][S]['batches'].append(record);save();print('chain',S,off+len(cur),'/',len(fam),flush=True)
  save()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--artifacts',required=True);p.add_argument('--initial',required=True);p.add_argument('--prior',required=True);p.add_argument('--out',required=True);p.add_argument('--device',default='mps');a=p.parse_args();run(pathlib.Path(a.artifacts),pathlib.Path(a.initial),pathlib.Path(a.prior),pathlib.Path(a.out),a.device)
