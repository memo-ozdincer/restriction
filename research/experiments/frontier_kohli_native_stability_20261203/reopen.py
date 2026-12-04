import argparse,collections,json,pathlib,time
import torch
from run import EXPECTED,sha,model_load,P

def run(a,initial,early,out,device):
 st=time.time();torch.set_num_threads(4);torch.manual_seed(601236);assert {k:sha(a/k) for k in EXPECTED}==EXPECTED
 source=P.parents[1]/'ut_published_composition/upstream/gpt_utils_extrapolation.py';assert sha(source)=='9d5685234dcf6961030dbe9c3955f4b6d03135b8a892792ba186f66c4e655d9a'
 orig=json.loads(initial.read_text());e=json.loads(early.read_text());prior=e['panels']['4']['rows'];assert len(prior)==24
 eligible=[(r,j) for r in prior for j in [0,1,4,5] if r['native']['pred'][j][-1]==r['target'][j]]
 def cf(arm):return sum(r['arms'][arm]['pred'][j][-1]==r['arms'][arm]['counterfactual_gold'][j] for r,j in eligible)/len(eligible)
 assert cf('different')-max(cf('noop'),cf('random_different'))>=.2
 def joint(arm):return sum(all(r['arms'][arm]['pred'][j+k][-1]==r['arms'][arm]['counterfactual_gold'][j+k] for k in [0,1]) for r in prior for j in [0,4])
 assert joint('different')>max(joint('noop'),joint('random_different'))
 m,v=model_load(a,device);m.eval();m.requires_grad_(False);m.num_iterations=16;work=collections.Counter();output={'native_result_sha':sha(initial),'early_result_sha':sha(early),'model_hashes':EXPECTED,'source_sha':sha(source),'device':device,'early_gate':{'eligible':len(eligible),'different':cf('different'),'noop':cf('noop'),'random':cf('random_different'),'joint_different':joint('different')},'rows':[]}
 def save():output['work']=dict(work);output['elapsed']=time.time()-st;out.write_text(json.dumps(output,indent=2))
 def fwd(rows,prefix_patch=None,pad_patch=None,mode='native'):
  ids=torch.tensor([list(r)+[0]*(50-len(r)) for r in rows],device=device);mask=(ids!=0).long();ct=0;reads=[];saved={}
  def hook(mod,inp,o):
   nonlocal ct
   ct+=1;h=o[0]
   if ct==2:saved['pad2']=h[:,-1,:]
   if ct==8:
    if prefix_patch is not None or pad_patch is not None:
     h=h.clone()
     if prefix_patch is not None:h[:,:5,:]=prefix_patch
     if pad_patch is not None:h[:,-1,:]=pad_patch
    saved['pad8']=h[:,-1,:];saved['prefix8']=h[:,:5,:]
   reads.append(m.lm_head(m.ln_f(h))[:,-1,:]);return(h,*o[1:])
  h=m.blocks[-1].register_forward_hook(hook)
  try:z=m(input_ids=ids,attention_mask=mask).logits[:,-1,:]
  finally:h.remove()
  assert torch.equal(z,reads[-1]) and ct==16;work[mode]+=len(rows)*50*4*16;return torch.stack(reads,1),saved
 def score(z,g,cf):
  p=z.softmax(-1);y=torch.tensor(g,device=device);c=torch.tensor(cf,device=device);return {'pred':p.argmax(-1).cpu().tolist(),'p':p.gather(-1,y[:,None,None].expand(-1,16,1)).squeeze(-1).cpu().tolist(),'cf':p.gather(-1,c[:,None,None].expand(-1,16,1)).squeeze(-1).cpu().tolist(),'gold':g,'counterfactual_gold':cf}
 def normed(x,r):return x/(x.norm(dim=-1,keepdim=True)+1e-12)*r.norm(dim=-1,keepdim=True)
 with torch.no_grad():
  rows=orig['panels']['4']['rows'];gen=torch.Generator(device='cpu').manual_seed(601237)
  for off in range(0,len(rows),4):
   cur=rows[off:off+4];full=[x for r in cur for x in r['rows']];g=[y for r in cur for y in r['target']];B=len(cur);idx=lambda xx:[6*i+j for i in range(B) for j in xx];si=idx([2,3,0,1,4,5]);di=idx([4,5,4,5,0,1]);cf=[g[j] for j in di]
   z,s=fwd(full);assert z.argmax(-1).tolist()==[v for r in cur for v in r['native']['pred']];pb=s['prefix8'];pad=s['pad8'];reset=s['pad2'];inv=float((pb[::2]-pb[1::2]).abs().max());assert inv<=1e-5
   pos=[full[j][:5]+full[i][5:] for i,j in enumerate(di)];assert pos==[full[j] for j in di];zz,_=fwd(pos,mode='input_positive');assert torch.equal(zz.argmax(-1),z[di].argmax(-1))
   rnorm=normed(reset,pad);rand=pad+normed(torch.randn(pad.shape,generator=gen).to(device),reset-pad);rndnorm=pad+normed(torch.randn(pad.shape,generator=gen).to(device),rnorm-pad)
   arms={'noop':(pb,pad),'same_prefix':(pb[si],None),'different_prefix':(pb[di],None),'reset_only':(None,reset),'random_reset_only':(None,rand),'same_reset':(pb[si],reset),'different_reset':(pb[di],reset),'different_reset_norm':(pb[di],rnorm),'different_random':(pb[di],rand),'different_random_norm':(pb[di],rndnorm)}
   rec=[]
   for i,r in enumerate(cur):rec.append({'index':off+i,'rows':r['rows'],'target':r['target'],'native':r['native'],'prefix_invariance_max':inv,'input_positive':score(zz[6*i:6*i+6],g[6*i:6*i+6],cf[6*i:6*i+6]),'arms':{}})
   for name,(p1,p2) in arms.items():
    pp,_=fwd(full,p1,p2,mode=name)
    if name=='noop':assert torch.equal(pp,z)
    for i,r in enumerate(rec):
     sl=slice(6*i,6*i+6);rr=score(pp[sl],g[sl],cf[sl]);rr['pad_displacement']=(p2[sl]-pad[sl]).norm(dim=-1).cpu().tolist() if p2 is not None else [0]*6;rr['prefix_displacement_per_slot']=(p1[sl]-pb[sl]).norm(dim=-1).cpu().tolist() if p1 is not None else [[0]*5]*6;r['arms'][name]=rr
   output['rows'].extend(rec);save();print('reopen',off+len(cur),'/',len(rows),flush=True)
 save()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--artifacts',required=True);p.add_argument('--initial',required=True);p.add_argument('--early',required=True);p.add_argument('--out',required=True);p.add_argument('--device',default='mps');a=p.parse_args();run(pathlib.Path(a.artifacts),pathlib.Path(a.initial),pathlib.Path(a.early),pathlib.Path(a.out),a.device)
