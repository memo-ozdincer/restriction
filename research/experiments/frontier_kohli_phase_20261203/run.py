import argparse,collections,json,pathlib,random,sys,time
import torch
P=pathlib.Path(__file__).resolve();sys.path.insert(0,str(P.parents[1]/'moonshot_council_20261203/reuse_llm_pilot'))
from frozen import sha,parse,model_load
EXPECTED={'checkpoint_epoch_5019.pt':'6d27c776e7e3a1b94ba6acdef573ea5bbfa3e22225211789809a28f969b23794','train.json':'7f56438ed63fdd66761848607c283a1f534815300896c466cb1d249858205aef','vocab.json':'54beefa3f1d310ad96376c80f2bbfbc689703d42188e41d211a1bafa416cbd93'}
def run(a,initial,out,device):
 st=time.time();torch.set_num_threads(4);torch.manual_seed(601239);assert {k:sha(a/k) for k in EXPECTED}==EXPECTED; source=P.parents[1]/'ut_published_composition/upstream/gpt_utils_extrapolation.py';assert sha(source)=='9d5685234dcf6961030dbe9c3955f4b6d03135b8a892792ba186f66c4e655d9a'; orig=json.loads(initial.read_text());m,v=model_load(a,device);m.eval();m.requires_grad_(False);E=m.token_embedding.weight.detach();work=collections.Counter()
 def save():res['work']=dict(work);res['elapsed']=time.time()-st;out.write_text(json.dumps(res,indent=2))
 def fwd(rows,T,d,patch=None,age=None,emb=None,att=False,mode='native'):
  ids=torch.tensor([list(r)+[0]*(50-len(r)) for r in rows],device=device);mask=(ids!=0).long();m.num_iterations=T;ct=0;reads=[];states={};attention=[];handles=[]
  def hook(mod,inp,o):
   nonlocal ct
   ct+=1;h=o[0]
   if ct==age and patch is not None:
    h=h.clone()
    for sl,val in patch:h[:,sl,:]=val
   if ct in [2,8,10,16]:states[ct]=h.clone()
   reads.append(m.lm_head(m.ln_f(h))[:,-1,:]);return(h,*o[1:])
  handles.append(m.blocks[-1].register_forward_hook(hook))
  if emb is not None:
   def inh(mod,inp,o):x=o.clone();x[:,0]=emb;return x
   handles.append(m.token_embedding.register_forward_hook(inh))
  if att:
   def pre(mod,args,kwargs):kwargs['output_attentions']=True;return args,kwargs
   def ah(mod,inp,o):
    w=o[1][:,:,-1,:].float();attention.append(torch.stack((w[:,:,:d+1].sum(-1),w[:,:,d+1:2*d+1].sum(-1),w[:,:,2*d+1:].sum(-1)),dim=-1).cpu().tolist())
   # register attention output before last block read/patch; all four layers each loop.
   for b in m.blocks:handles.extend([b.register_forward_pre_hook(pre,with_kwargs=True),b.register_forward_hook(ah)])
  try:z=m(input_ids=ids,attention_mask=mask).logits[:,-1,:]
  finally:
   for h in handles:h.remove()
  assert ct==T and torch.equal(z,reads[-1]);work[mode]+=len(rows)*50*4*T;return torch.stack(reads,1),states,attention
 def score(z,g,cf=None):
  p=z.softmax(-1);y=torch.tensor(g,device=device);r={'pred':p.argmax(-1).cpu().tolist(),'p':p.gather(-1,y[:,None,None].expand(-1,z.shape[1],1)).squeeze(-1).cpu().tolist(),'gold':g}
  if cf is not None:
   c=torch.tensor(cf,device=device);r['cf']=p.gather(-1,c[:,None,None].expand(-1,z.shape[1],1)).squeeze(-1).cpu().tolist();r['counterfactual_gold']=cf
  return r
 def normed(x,r):return x/(x.norm(dim=-1,keepdim=True)+1e-12)*r.norm(dim=-1,keepdim=True)
 res={'hashes':EXPECTED,'upstream_sha':sha(source),'initial_sha':sha(initial),'device':device,'rows':[],'external':{},'fits':{}}
 gen=torch.Generator(device='cpu').manual_seed(601241)
 def noise(d):return normed(torch.randn(d.shape,generator=gen).to(device),d)
 with torch.no_grad():
  rows=orig['panels']['4']['rows'];assert orig['panels']['4']['native_qualified'];d=4
  for off in range(0,len(rows),4):
   cur=rows[off:off+4];full=[x for r in cur for x in r['rows']];g=[y for r in cur for y in r['target']];B=len(cur);idx=lambda xx:[6*i+j for i in range(B) for j in xx];si=idx([2,3,0,1,4,5]);di=idx([4,5,4,5,0,1]);cf=[g[j] for j in di]
   z,s,at=fwd(full,16,d,att=True);assert z.argmax(-1).tolist()==[v for r in cur for v in r['native']['pred']];h2,h8,h16=s[2],s[8],s[16];p2=h2[:,:5];p8=h8[:,:5];assert float((p8[::2]-p8[1::2]).abs().max())==0 and float((p2[::2]-p2[1::2]).abs().max())==0
   pos=[full[j][:5]+full[i][5:] for i,j in enumerate(di)];zz,_,_=fwd(pos,16,d,mode='input_positive');assert torch.equal(zz.argmax(-1),z[di].argmax(-1))
   arms={'noop2':(2,[(slice(0,5),p2)]),'same_age_same':(2,[(slice(0,5),p2[si])]),'same_age_different':(2,[(slice(0,5),p2[di])]),'reverse_same':(2,[(slice(0,5),p8[si])]),'reverse_different':(2,[(slice(0,5),p8[di])]),'reverse_same_norm':(2,[(slice(0,5),normed(p8[si],p2))]),'reverse_different_norm':(2,[(slice(0,5),normed(p8[di],p2))]),'reverse_random_same':(2,[(slice(0,5),p2+noise(p8[si]-p2))]),'reverse_random_different':(2,[(slice(0,5),p2+noise(p8[di]-p2))]),'late_different':(8,[(slice(0,5),p8[di])]),'rewind_all':(8,[(slice(None),h2)]),'rewind_suffix':(8,[(slice(5,9),h2[:,5:9])]),'rewind_suffix_pad':(8,[(slice(5,9),h2[:,5:9]),(-1,h2[:,-1])]),'rewind_all_donor2':(8,[(slice(None),h2),(slice(0,5),p2[di])]),'rewind_all_donor8':(8,[(slice(None),h2),(slice(0,5),p8[di])]),'rewind_suffix_pad_donor8':(8,[(slice(5,9),h2[:,5:9]),(-1,h2[:,-1]),(slice(0,5),p8[di])])}
   # Geometry is native, with separate role-specific norms/cosines.
   rec=[]
   for i,r in enumerate(cur):
    sl=slice(6*i,6*i+6);geom={}
    for role,sl2 in [('prefix',slice(0,5)),('suffix',slice(5,9)),('pad',slice(-1,None))]:
     aa,bb,cc=h2[sl,sl2],h8[sl,sl2],h16[sl,sl2];geom[role]={'norm2':aa.norm(dim=-1).cpu().tolist(),'norm8':bb.norm(dim=-1).cpu().tolist(),'norm16':cc.norm(dim=-1).cpu().tolist(),'cos2_8':torch.nn.functional.cosine_similarity(aa,bb,dim=-1).cpu().tolist(),'cos8_16':torch.nn.functional.cosine_similarity(bb,cc,dim=-1).cpu().tolist()}
    rec.append({'index':off+i,'target':r['target'],'mid':r['mid'],'native':r['native'],'attention':[[a[j] for j in range(6*i,6*i+6)] for a in at],'geom':geom,'input_positive':score(zz[sl],g[sl],cf[sl]),'arms':{}})
   for name,(age,patch) in arms.items():
    pp,_,_=fwd(full,16,d,patch,age,mode=name)
    if name=='noop2':assert torch.equal(pp,z)
    if name=='rewind_all':assert torch.equal(pp[:,-1],z[:,9]),(pp[:,-1]-z[:,9]).abs().max()
    for i,r in enumerate(rec):sl=slice(6*i,6*i+6);r['arms'][name]=score(pp[sl],g[sl],cf[sl])
   res['rows'].extend(rec);save();print('native phase',off+len(cur),'/',len(rows),flush=True)
  # Training-only explicit fit bank; no true answer labels used.
  train=json.loads((a/'train.json').read_text());held=set(tuple(p) for q in orig['panels'].values() for r in q['rows'] for p in r['prefix']);rng=random.Random(601240)
  for d in [4,8]:
   fit=[parse(r['input_text'],v) for r in train if r['type']==f'{d-2}hop_train'];fit=[r for r in fit if len(r)==d+1 and tuple(r) not in held];fit=rng.sample(fit,96);assert not any(tuple(r) in held for r in fit)
   a2=[];a8=[];em=[]
   for i in range(0,96,24):z,s,_=fwd(fit[i:i+24],8,d,mode='fit');a2.append(s[2][:,-1]);a8.append(s[8][:,-1]);em.append(E[z[:,-1].argmax(-1)])
   h2=torch.cat(a2);h8=torch.cat(a8);ee=torch.cat(em);phase=(h2-h8).mean(0);align=(ee-h8).mean(0);res['fits'][d]={'train_ids':fit,'phase':phase.cpu().tolist(),'alignment':align.cpu().tolist(),'phase_norm':float(phase.norm()),'align_norm':float(align.norm())};res['external'][d]=[]
   for off in range(0,24,4):
    cur=orig['panels'][str(d)]['rows'][off:off+4];pref=[x for r in cur for x in r['prefix']];mid=[x for r in cur for x in r['mid']];z,s,_=fwd(pref,8,d,mode='external_prefix');raw=s[8][:,-1];arg=z[:,-1].argmax(-1);soft=z[:,-1].softmax(-1)@E;Pidx=[i for i in range(len(pref)) for _ in [0,1]];g=[x for r in cur for x in r['target']];suffix=[r['suffix'][j] for r in cur for _ in [0,1,2] for j in [0,1]];given=[[int(arg[i]),*ss] for i,ss in zip(Pidx,suffix)];fake=[[1,*ss] for ss in suffix];meanref=E[arg];rndp=noise(phase);rnda=noise(align)
    arms={'hard':None,'soft':soft,'raw':raw,'norm_raw':normed(raw,meanref),'phase':raw+phase,'phase_norm':normed(raw+phase,meanref),'phase_random':raw+rndp,'phase_random_norm':normed(raw+rndp,meanref),'align':raw+align,'align_norm':normed(raw+align,meanref),'align_random':raw+rnda,'align_random_norm':normed(raw+rnda,meanref)}
    rec={'index':off,'prefix':score(z,mid),'targets':g,'arms':{}}
    for name,e0 in arms.items():
     pp,_,_=fwd(given if e0 is None else fake,8,d,emb=None if e0 is None else e0[Pidx],mode='external_'+name);rec['arms'][name]=score(pp,g)
    res['external'][d].append(rec);save();print('external phase',d,off+len(cur),'/24',flush=True)
  save()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--artifacts',required=True);p.add_argument('--initial',required=True);p.add_argument('--out',required=True);p.add_argument('--device',default='mps');a=p.parse_args();run(pathlib.Path(a.artifacts),pathlib.Path(a.initial),pathlib.Path(a.out),a.device)
