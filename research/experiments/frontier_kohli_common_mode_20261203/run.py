import argparse,collections,json,pathlib,random,sys,time
import torch
P=pathlib.Path(__file__).resolve();sys.path.insert(0,str(P.parents[1]/'moonshot_council_20261203/reuse_llm_pilot'))
from frozen import sha,parse,model_load
EXPECTED={'checkpoint_epoch_5019.pt':'6d27c776e7e3a1b94ba6acdef573ea5bbfa3e22225211789809a28f969b23794','train.json':'7f56438ed63fdd66761848607c283a1f534815300896c466cb1d249858205aef','vocab.json':'54beefa3f1d310ad96376c80f2bbfbc689703d42188e41d211a1bafa416cbd93'}

def run(a,out,device):
 st=time.time();torch.set_num_threads(4);torch.manual_seed(601263);assert {k:sha(a/k) for k in EXPECTED}==EXPECTED;src=P.parents[1]/'ut_published_composition/upstream/gpt_utils_extrapolation.py';assert sha(src)=='9d5685234dcf6961030dbe9c3955f4b6d03135b8a892792ba186f66c4e655d9a';m,v=model_load(a,device);m.eval();m.requires_grad_(False);work=collections.Counter();res={'hashes':EXPECTED,'source':sha(src),'device':device,'families':[],'fit':{}}
 def save():res['elapsed']=time.time()-st;res['work']=dict(work);out.write_text(json.dumps(res,indent=2))
 def fwd(rows,T=16,patch=None,mode='native'):
  ids=torch.tensor([list(r)+[0]*(50-len(r)) for r in rows],device=device);mask=(ids!=0).long();m.num_iterations=T;ct=0;read=[];hs={}
  def hook(mod,inp,o):
   nonlocal ct
   ct+=1;h=o[0]
   if ct==2 and patch is not None:h=h.clone();h[:,:5]=patch
   if ct in [2,8]:hs[ct]=h[:,:5].clone()
   read.append(m.lm_head(m.ln_f(h))[:,-1,:]);return(h,*o[1:])
  h=m.blocks[-1].register_forward_hook(hook)
  try:z=m(input_ids=ids,attention_mask=mask).logits[:,-1,:]
  finally:h.remove()
  assert ct==T and torch.equal(z,read[-1]);work[mode]+=len(rows)*50*4*T;return torch.stack(read,1),hs
 def score(z,g,cf=None):
  x=z.softmax(-1);y=torch.tensor(g,device=device);r={'pred':x.argmax(-1).cpu().tolist(),'p':x.gather(-1,y[:,None,None].expand(-1,z.shape[1],1)).squeeze(-1).cpu().tolist(),'gold':g}
  if cf is not None:
   c=torch.tensor(cf,device=device);r['cf_gold']=cf;r['cf_p']=x.gather(-1,c[:,None,None].expand(-1,z.shape[1],1)).squeeze(-1).cpu().tolist()
  return r
 train=json.loads((a/'train.json').read_text());known={tuple(parse(r['input_text'],v)) for r in train};tr={}
 for r in train:
  if r['type']=='atomic':e,s=parse(r['input_text'],v);tr[e,s]=parse(r['target_text'],v)[-2]
 assert len(tr)==2000;inv={(y,s):e for(e,s),y in tr.items()};assert len(inv)==2000;es=[v[f'<e_{i}>'] for i in range(200)];rs=[v[f'<r_{i}>'] for i in range(10)]
 def apply(e,seq):
  for s in seq:e=tr[e,s]
  return e
 def start(e,seq):
  for s in reversed(seq):e=inv[e,s]
  return e
 old=json.loads((P.parents[1]/'frontier_kohli_native_stability_20261203/result.json').read_text());prev=json.loads((P.parents[1]/'moonshot_council_20261203/reuse_llm_pilot/raw.json').read_text());multi=json.loads((P.parents[1]/'frontier_kohli_phase_20261203/multistage_result.json').read_text())
 for q in old['panels'].values():
  for r in q['rows']:known.update(tuple(x) for x in r['rows'])
 for r in prev['families']:known.update(tuple([e,*p,*s]) for e,p in zip(r['starts'],r['prefix']) for s in r['suffix'])
 for q in multi['panels'].values():
  for f in q['families']:known.update(tuple(x) for x in f['full'])
 rng=random.Random(601261);fams=[]
 while len(fams)<24:
  m0=rng.choice(es);c0=rng.choice([x for x in es if x!=m0]);mid=[m0,m0,c0];p=[rng.choices(rs,k=4) for _ in mid];starts=[start(x,y) for x,y in zip(mid,p)];sa=rng.choices(rs,k=4);sb=sa.copy();j=rng.randrange(4);sb[j]=rng.choice([r for r in rs if r!=sa[j]]);suffix=[sa,sb];g=[apply(x,s) for x in mid for s in suffix]
  if g[0]==g[1] or g[4]==g[5]:continue
  rows=[tuple([e,*q,*s]) for e,q in zip(starts,p) for s in suffix]
  if len(set(rows))!=6 or any(x in known for x in rows):continue
  known.update(rows);fams.append({'rows':rows,'mid':mid,'target':g,'prefix':[[e,*q] for e,q in zip(starts,p)],'suffix':suffix})
 rng=random.Random(601262);fit=rng.sample([parse(r['input_text'],v) for r in train if r['type']=='6hop_train' and len(parse(r['input_text'],v))==9],96);assert not set(map(tuple,fit))&set(tuple(x) for f in fams for x in f['rows']);res['families']=fams;res['fit']['ids']=fit
 gen=torch.Generator(device='cpu').manual_seed(601264)
 def normed(h,n):return h/(h.norm(dim=-1,keepdim=True)+1e-12)*n
 with torch.no_grad():
  a2=[];a8=[]
  for i in range(0,96,24):_,h=fwd(fit[i:i+24],8,mode='fit');a2.append(h[2]);a8.append(h[8]);
  h2=torch.cat(a2);h8=torch.cat(a8);d=h2-h8;delta=d.mean(0);N=h2.norm(dim=-1,keepdim=True).mean(0);rand=normed(torch.randn(delta.shape,generator=gen).to(device),delta.norm(dim=-1,keepdim=True));halves=torch.nn.functional.cosine_similarity(d[:48].mean(0),d[48:].mean(0),dim=-1);res['fit'].update(delta=delta.cpu().tolist(),train_norm=N.cpu().tolist(),random_shift=rand.cpu().tolist(),half_cos=halves.cpu().tolist(),delta_norm=delta.norm(dim=-1).cpu().tolist());save()
  cache=[];res['rows']=[]
  for off in range(0,24,4):
   cur=fams[off:off+4];rows=[x for f in cur for x in f['rows']];g=[y for f in cur for y in f['target']];z,h=fwd(rows);invmax=max(float((a[::2]-a[1::2]).abs().max()) for a in h.values());assert invmax==0;cache.append((cur,z,h));
   for i,f in enumerate(cur):sl=slice(i*6,i*6+6);res['rows'].append({'index':off+i,'target':f['target'],'native':score(z[sl],g[sl]),'invariance_max':invmax,'arms':{}})
  res['native_correct']=sum(y[-1]==g for r in res['rows'] for y,g in zip(r['native']['pred'],r['target']));save();print('native',res['native_correct'],'/144',flush=True)
  if res['native_correct']<137:return
  for off,(cur,z,h) in enumerate(cache):
   rows=[x for f in cur for x in f['rows']];g=[y for f in cur for y in f['target']];idx=lambda ss:[6*i+j for i in range(len(cur)) for j in ss];si=idx([2,3,0,1,4,5]);di=idx([4,5,4,5,0,1]);cf=[g[j] for j in di];p2=h[2];p8=h[8];positive=[rows[j][:5]+rows[i][5:] for i,j in enumerate(di)];assert positive==[rows[j] for j in di];zp,_=fwd(positive,mode='input_positive');assert torch.equal(zp.argmax(-1),z[di].argmax(-1));
   # For efficiency each arm runs one batch holding both semantic permutations; no recipient context changed.
   for name,fun in [('same_age',lambda q:p2[q]),('raw',lambda q:p8[q]),('delta',lambda q:p8[q]+delta),('delta_norm',lambda q:normed(p8[q]+delta,N)),('norm',lambda q:normed(p8[q],N)),('random',lambda q:p8[q]+rand),('random_norm',lambda q:normed(p8[q]+rand,N)),('wrong_sign',lambda q:p8[q]-delta),('feature_center',lambda q:p8[q]-p8[q].mean(dim=-1,keepdim=True)),('feature_center_norm',lambda q:normed(p8[q]-p8[q].mean(dim=-1,keepdim=True),N))]:
    for sem,index in [('same',si),('different',di)]:
     zz,_=fwd(rows,patch=fun(index),mode=name+'_'+sem)
     for i,f in enumerate(cur):sl=slice(i*6,i*6+6);res['rows'][off*4+i]['arms'][name+'_'+sem]=score(zz[sl],g[sl],cf[sl])
   zz,_=fwd(rows,patch=p2,mode='noop');assert torch.equal(zz,z)
   for i,f in enumerate(cur):sl=slice(i*6,i*6+6);r=res['rows'][off*4+i];r['arms']['noop']=score(zz[sl],g[sl],cf[sl]);r['arms']['input_positive']=score(zp[sl],g[sl],cf[sl])
   save();print('probe',off*4+len(cur),'/24',flush=True)
 save()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--artifacts',required=True);p.add_argument('--out',required=True);p.add_argument('--device',default='mps');a=p.parse_args();run(pathlib.Path(a.artifacts),pathlib.Path(a.out),a.device)
