import argparse,collections,json,pathlib,time
import torch
from run import EXPECTED,sha,model_load,P

def run(a,initial,out,device):
 st=time.time();torch.set_num_threads(4);torch.manual_seed(601234);assert {k:sha(a/k) for k in EXPECTED}==EXPECTED
 source=P.parents[1]/'ut_published_composition/upstream/gpt_utils_extrapolation.py';assert sha(source)=='9d5685234dcf6961030dbe9c3955f4b6d03135b8a892792ba186f66c4e655d9a'
 orig=json.loads(initial.read_text());m,v=model_load(a,device);m.eval();m.requires_grad_(False);m.num_iterations=16
 work=collections.Counter();output={'native_result_sha':sha(initial),'model_hashes':EXPECTED,'source_sha':sha(source),'device':device,'panels':{}}
 def save():output['work']=dict(work);output['elapsed']=time.time()-st;out.write_text(json.dumps(output,indent=2))
 def fwd(rows,d,age,patch=None,mode='native'):
  ids=torch.tensor([list(r)+[0]*(50-len(r)) for r in rows],device=device);mask=(ids!=0).long();ct=0;reads=[];block=[]
  def hook(mod,inp,o):
   nonlocal ct
   ct+=1;h=o[0]
   if ct==age:
    if patch is not None:h=h.clone();h[:,:d+1,:]=patch
    block.append(h[:,:d+1,:])
   reads.append(m.lm_head(m.ln_f(h))[:,-1,:]);return(h,*o[1:])
  h=m.blocks[-1].register_forward_hook(hook)
  try:z=m(input_ids=ids,attention_mask=mask).logits[:,-1,:]
  finally:h.remove()
  assert torch.equal(z,reads[-1]) and ct==16 and len(block)==1;work[mode]+=len(rows)*50*4*16;return torch.stack(reads,1),block[0]
 def score(z,g,cf):
  p=z.softmax(-1);y=torch.tensor(g,device=device);c=torch.tensor(cf,device=device);return {'pred':p.argmax(-1).cpu().tolist(),'p':p.gather(-1,y[:,None,None].expand(-1,16,1)).squeeze(-1).cpu().tolist(),'cf':p.gather(-1,c[:,None,None].expand(-1,16,1)).squeeze(-1).cpu().tolist(),'gold':g,'counterfactual_gold':cf}
 def normed(x,r):return x/(x.norm(dim=-1,keepdim=True)+1e-12)*r.norm(dim=-1,keepdim=True)
 with torch.no_grad():
  for depth,p in orig['panels'].items():
   if not p['native_qualified']:continue
   d=int(depth);age=d//2;rows=p['rows'];q={'depth':d,'age':age,'rows':[]};output['panels'][depth]=q;gen=torch.Generator(device='cpu').manual_seed(601235+d)
   for off in range(0,len(rows),4):
    cur=rows[off:off+4];full=[x for r in cur for x in r['rows']];g=[y for r in cur for y in r['target']];B=len(cur);idx=lambda xx:[6*i+j for i in range(B) for j in xx];si=idx([2,3,0,1,4,5]);di=idx([4,5,4,5,0,1]);cf=[g[j] for j in di]
    z,base=fwd(full,d,age,mode='native');assert z.argmax(-1).tolist()==[v for r in cur for v in r['native']['pred']]
    inv=float((base[::2]-base[1::2]).abs().max());assert inv<=1e-5
    # Whole prefix IDs replaced; aligned same suffix makes equivalent full query exactly donor row.
    pos=[full[j][:d+1]+full[i][d+1:] for i,j in enumerate(di)];assert pos==[full[j] for j in di];zz,_=fwd(pos,d,age,mode='input_positive');assert torch.equal(zz.argmax(-1),z[di].argmax(-1))
    same=base[si];dif=base[di];rand=lambda delta:normed(torch.randn(delta.shape,generator=gen).to(device),delta);arms={'noop':base,'same':same,'same_norm':normed(same,base),'different':dif,'different_norm':normed(dif,base),'random_same':base+rand(same-base),'random_different':base+rand(dif-base)}
    rec=[]
    for i,r in enumerate(cur):rec.append({'index':off+i,'rows':r['rows'],'target':r['target'],'native':r['native'],'prefix_invariance_max':inv,'input_positive':score(zz[6*i:6*i+6],g[6*i:6*i+6],cf[6*i:6*i+6]),'arms':{}})
    for name,patch in arms.items():
     pp,_=fwd(full,d,age,patch,mode=name)
     if name=='noop':assert torch.equal(pp,z)
     for i,r in enumerate(rec):
      sl=slice(6*i,6*i+6);rr=score(pp[sl],g[sl],cf[sl]);rr['displacement_per_slot']=(patch[sl]-base[sl]).norm(dim=-1).cpu().tolist();r['arms'][name]=rr
    q['rows'].extend(rec);save();print('prefix block',d,off+len(cur),'/',len(rows),flush=True)
 save()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--artifacts',required=True);p.add_argument('--initial',required=True);p.add_argument('--out',required=True);p.add_argument('--device',default='mps');a=p.parse_args();run(pathlib.Path(a.artifacts),pathlib.Path(a.initial),pathlib.Path(a.out),a.device)
