import argparse,collections,hashlib,json,pathlib,random,sys,time
import torch
P=pathlib.Path(__file__).resolve(); sys.path.insert(0,str(P.parents[1]/'moonshot_council_20261203/reuse_llm_pilot'))
from frozen import sha,parse,model_load
EXPECTED={'checkpoint_epoch_5019.pt':'6d27c776e7e3a1b94ba6acdef573ea5bbfa3e22225211789809a28f969b23794','train.json':'7f56438ed63fdd66761848607c283a1f534815300896c466cb1d249858205aef','vocab.json':'54beefa3f1d310ad96376c80f2bbfbc689703d42188e41d211a1bafa416cbd93'}

def bank(a,vocab):
 data=json.loads((a/'train.json').read_text());known={tuple(parse(r['input_text'],vocab)) for r in data};tr={}
 for r in data:
  if r['type']=='atomic':e,rel=parse(r['input_text'],vocab);tr[e,rel]=parse(r['target_text'],vocab)[-2]
 assert len(tr)==2000;inv={(v,r):e for (e,r),v in tr.items()};assert len(inv)==2000
 old=json.loads((P.parents[1]/'moonshot_council_20261203/reuse_llm_pilot/raw.json').read_text())
 for f in old['families']:
  for e,p in zip(f['starts'],f['prefix']):
   for s in f['suffix']:known.add(tuple([e,*p,*s]))
 es=[vocab[f'<e_{i}>'] for i in range(200)];rs=[vocab[f'<r_{i}>'] for i in range(10)]
 def apply(e,s):
  for r in s:e=tr[e,r]
  return e
 def start(e,s):
  for r in reversed(s):e=inv[e,r]
  return e
 rng=random.Random(601231); panels={};seen=set()
 for d in [4,8]:
  fam=[]
  while len(fam)<24:
   m=rng.choice(es);c=rng.choice([x for x in es if x!=m]);mid=[m,m,c];prefs=[rng.choices(rs,k=d) for _ in range(3)]
   if prefs[0]==prefs[1]:continue
   starts=[start(v,s) for v,s in zip(mid,prefs)];su=rng.choices(rs,k=d);sv=su.copy();j=rng.randrange(d);sv[j]=rng.choice([r for r in rs if r!=su[j]]);suffix=[su,sv]
   targets=[apply(v,s) for v in mid for s in suffix]
   if targets[0]==targets[1] or targets[4]==targets[5]:continue
   queries=[tuple([e,*p,*s]) for e,p in zip(starts,prefs) for s in suffix]
   if len(set(queries))!=6 or any(x in known or x in seen for x in queries):continue
   seen.update(queries);fam.append(dict(mid=mid,prefix=[[e,*p] for e,p in zip(starts,prefs)],suffix=suffix,rows=queries,target=targets,depth=d))
  panels[d]=fam
 official=[]
 for r in json.loads((a/'test_small.json').read_text()):
  if r['type']=='12hop_test':x=parse(r['input_text'],vocab);y=parse(r['target_text'],vocab)[-2];assert apply(x[0],x[1:])==y;official.append((x,y))
 assert len(official)==50
 return panels,official

def run(a,out,device):
 st=time.time();torch.manual_seed(601232);torch.set_num_threads(4)
 actual={k:sha(a/k) for k in EXPECTED};assert actual==EXPECTED; source=P.parents[1]/'ut_published_composition/upstream/gpt_utils_extrapolation.py';assert sha(source)=='9d5685234dcf6961030dbe9c3955f4b6d03135b8a892792ba186f66c4e655d9a'
 m,vocab=model_load(a,device);panels,official=bank(a,vocab);m.eval();m.requires_grad_(False);work=collections.Counter()
 def fwd(rows,T,marker=None,age=None,patch=None,mode='native'):
  ids=torch.tensor([list(r)+[0]*(50-len(r)) for r in rows],device=device);mask=(ids!=0).long();m.num_iterations=T; hidden=[]; markers=[];read=[];ct=0
  def hook(mod,inp,o):
   nonlocal ct
   ct+=1;h=o[0]
   if ct==age and patch is not None:
    h=h.clone();h[:,-1,:]=patch
   hidden.append(h[:,-1,:]);markers.append(h[:,marker,:] if marker is not None else h[:,-1,:]);read.append(m.lm_head(m.ln_f(h))[:,-1,:]);return (h,*o[1:])
  h=m.blocks[-1].register_forward_hook(hook)
  try:z=m(input_ids=ids,attention_mask=mask).logits[:,-1,:]
  finally:h.remove()
  assert ct==T and torch.equal(z,read[-1]);work[mode]+=len(rows)*50*4*T
  return torch.stack(read,1),torch.stack(hidden,1),torch.stack(markers,1)
 def score(z,gold,other=None):
  g=torch.tensor(gold,device=device);pr=z.softmax(-1);pred=pr.argmax(-1)
  result=dict(pred=pred.cpu().tolist(),p=pr.gather(-1,g[:,None,None].expand(-1,z.shape[1],1)).squeeze(-1).cpu().tolist(),confidence=pr.amax(-1).cpu().tolist(),gold=list(gold))
  if other is not None:
   other=torch.tensor(other,device=device);result['counterfactual_p']=pr.gather(-1,other[:,None,None].expand(-1,z.shape[1],1)).squeeze(-1).cpu().tolist();result['counterfactual_gold']=other.cpu().tolist()
  return result
 result=dict(device=device,torch=torch.__version__,model_params=sum(p.numel() for p in m.parameters()),hashes=actual,upstream_sha=sha(source),panels={},official=[])
 def save():result['work']=dict(work);result['elapsed']=time.time()-st;out.write_text(json.dumps(result,indent=2));
 with torch.no_grad():
  for off in range(0,len(official),10):
   xs,ys=zip(*official[off:off+10]);z,h,ms=fwd(xs,8,mode='official');result['official'].append(score(z,ys))
  result['official_correct']=sum(p[-1]==g for b in result['official'] for p,g in zip(b['pred'],b['gold']));save();print('official',result['official_correct'],flush=True)
  if result['official_correct']<48:return
  for d,fams in panels.items():
   p=dict(depth=d,rows=[]);cache=[];result['panels'][d]=p
   for off in range(0,len(fams),4):
    cur=fams[off:off+4];rows=[x for f in cur for x in f['rows']];g=[y for f in cur for y in f['target']];z,h,ms=fwd(rows,16,marker=d,mode='native');ps=[x for f in cur for x in f['prefix']];mid=[y for f in cur for y in f['mid']];zp,hp,_=fwd(ps,8,marker=d,mode='prefix');cache.append((cur,z,h,ms,zp,hp))
    for i,f in enumerate(cur):
     rr=dict(**f,native=score(z[6*i:6*i+6],f['target']),prefix_probe=score(zp[3*i:3*i+3],f['mid']),causal_prefix_max=float((ms[6*i:6*i+6:2]-ms[6*i+1:6*i+6:2]).abs().max()),norm=h[6*i:6*i+6].norm(dim=-1).cpu().tolist());p['rows'].append(rr)
   p['native_correct']=sum(x[-1]==g for r in p['rows'] for x,g in zip(r['native']['pred'],r['target']));p['native_qualified']=p['native_correct']>=137;save();print('native',d,p['native_correct'],'/144',flush=True)
   if not p['native_qualified']:continue
   gen=torch.Generator(device='cpu').manual_seed(601233+d)
   def normed(x,ref):return x/(x.norm(dim=-1,keepdim=True)+1e-12)*ref.norm(dim=-1,keepdim=True)
   def random_delta(delta):return normed(torch.randn(delta.shape,generator=gen).to(device),delta)
   for age in [d//2,8]:
    for off,(cur,z,h,ms,zp,hp) in enumerate(cache):
     rows=[x for f in cur for x in f['rows']];g=[y for f in cur for y in f['target']];base=h[:,age-1,:];pref=hp[:,age-1,:];B=len(cur)
     def idx(ss):return [i*6+j for i in range(B) for j in ss]
     si=idx([2,3,0,1,4,5]);di=idx([4,5,4,5,0,1]);xi=idx([1,0,3,2,5,4]);pi=[i*3+j for i in range(B) for j in [0,0,1,1,2,2]];pd=[i*3+j for i in range(B) for j in [2,2,2,2,0,0]]
     same=base[si];dif=base[di];cross=base[xi];rand_s=base+random_delta(same-base);rand_d=base+random_delta(dif-base);p0=pref[pi];p1=pref[pd]
     patches={'noop':base,'same':same,'same_norm':normed(same,base),'different':dif,'different_norm':normed(dif,base),'cross_suffix':cross,'random_same':rand_s,'random_different':rand_d,'prefix_same':p0,'prefix_same_norm':normed(p0,base),'prefix_different':p1,'prefix_different_norm':normed(p1,base)}
     for name,patch in patches.items():
      z2,h2,_=fwd(rows,16,age=age,patch=patch,mode=f'{d}_{age}_{name}');
      if name=='noop':assert torch.equal(z,z2)
      other=[g[i] for i in xi if name=='cross_suffix'] if name=='cross_suffix' else [g[i] for i in di]
      for i,f in enumerate(cur):
       rr=p['rows'][off*4+i];ar=rr.setdefault('arms',{}).setdefault(str(age),{});sl=slice(i*6,i*6+6);ar[name]=score(z2[sl],g[sl],other[sl]);ar[name]['displacement']=(patch[sl]-base[sl]).norm(dim=-1).cpu().tolist();ar[name]['post_norm']=h2[sl].norm(dim=-1).cpu().tolist()
     print('probe',d,age,off+1,'/',len(cache),flush=True);save()
   # Gate interpretation offline; no training inside this script.
  save()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--artifacts',required=True);p.add_argument('--out',required=True);p.add_argument('--device',default='mps');a=p.parse_args();run(pathlib.Path(a.artifacts),pathlib.Path(a.out),a.device)
