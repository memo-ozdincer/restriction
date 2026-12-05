"""Frozen native TRM checkpoint; same reviewed class extraction as prior harness."""
import argparse,ast,dataclasses,json,time,math,random,collections,os
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
from torch import nn
from safetensors.torch import load_file
from data import valid,solve
def main():
 p=argparse.ArgumentParser();p.add_argument('--model',required=True);p.add_argument('--banks',required=True);p.add_argument('--out',required=True);a=p.parse_args();st=time.monotonic()
 src=Path(a.model);tree=ast.parse((src/'trm.py').read_text());allow={'Config','trunc_normal_','rms_norm','rotary','Linear','SwiGLU','Attention','Block','TRM'}
 defs=[node for node in tree.body if isinstance(node,(ast.ClassDef,ast.FunctionDef)) and node.name in allow];assert len(defs)==len(allow)
 env=dict(torch=torch,nn=nn,F=F,math=math,dataclass=dataclasses.dataclass,SEQ_LEN=81,VOCAB=11,FRONT=16,EXPANSION=4);exec(compile(ast.Module(body=defs,type_ignores=[]),str(src/'trm.py'),'exec'),env)
 cfg=env['Config'](**json.loads((src/'config.json').read_text()));m=env['TRM'](cfg,torch.bfloat16);m.load_state_dict(load_file(src/'model.safetensors'));m.cuda().eval();m.requires_grad_(False)
 doc=json.loads(Path(a.banks).read_text());boards=doc['data']['public9']['boards'];indices=doc['data']['public9']['indices'];rng=random.Random(604519);rows=[];work=collections.Counter()
 for i,b in enumerate(boards):
  counts=collections.Counter(b);opts=[(counts[u]+counts[v],rng.random(),u,v) for u in range(1,10) for v in range(u+1,10) if counts[u]+counts[v]>0];_,_,u,v=min(opts);edit=[v if x==u else u if x==v else x for x in b]
  sol,calls=solve(b,9,3,3,cap=2);assert len(sol)==1,(i,len(sol));target=sol[0];other=[v if x==u else u if x==v else x for x in target];assert valid(other,edit,9,3,3)
  # Add exact already implied clue as irrelevant edit control; no answer token injected into hidden y/z.
  j=rng.choice([j for j,x in enumerate(b) if not x]);ctrl=b.copy();ctrl[j]=target[j]
  rows.append(dict(index=i,public_index=indices[i],original=b,edited=edit,control=ctrl,swap=[u,v],n_clue_edits=sum(x!=y for x,y in zip(b,edit)),control_index=j,solver_calls=calls))
 output=dict(rows=rows,results=[],checkpoint='jgalego/trm-sudoku-extreme@30156fa12589440ab3c89ac2de1472e49335a8aa',params=sum(x.numel() for x in m.parameters()),torch=torch.__version__,hardware=torch.cuda.get_device_name(),seed=604519)
 def save():
  output['work']=dict(work);output['elapsed']=time.monotonic()-st;output['peak_gpu_bytes']=torch.cuda.max_memory_allocated();Path(a.out).write_text(json.dumps(output,separators=(',',':'))+'\n')
 def forward_emb(y,z,x):
  rope=None if cfg.mlp_t else (m.rope_cos,m.rope_sin)
  for _ in range(cfg.h_cycles):y,z=m.recurse(x,y,z,rope)
  return y.detach(),z.detach(),m.lm_head(y)[:,16:],m.q_head(y[:,0]).float()[:,0]
 def emb(p):return m.embed(torch.tensor(p,device='cuda')+1)
 def trajectory(y,z,x,puzzle,steps,tag,pre=None,ages=(),ref=None):
  records=[];snap={}
  for t in range(1,steps+1):
   y,z,l,q=forward_emb(y,z,pre if pre is not None and t<=2 else x);work[tag]+=len(y)*cfg.h_cycles*(cfg.l_cycles+1)*cfg.layers
   pred=(l.argmax(-1)-1).cpu().tolist()
   y_rms=y.float().square().mean((1,2)).sqrt().tolist();z_rms=z.float().square().mean((1,2)).sqrt().tolist()
   row=dict(tick=t,grid=pred,q=q.cpu().tolist(),valid=[valid(v,b,9,3,3) for v,b in zip(pred,puzzle)],y_rms=y_rms,z_rms=z_rms,
     n_clue_errors=[sum(c!=0 and c!=g for c,g in zip(b,v)) for b,v in zip(puzzle,pred)])
   if ref is not None and t in ref:
    yr,zr=ref[t];row['distance_y_cold']=(y.float()-yr.float()).square().mean((1,2)).sqrt().tolist();row['distance_z_cold']=(z.float()-zr.float()).square().mean((1,2)).sqrt().tolist()
   records.append(row)
   if t in ages:snap[t]=(y.clone(),z.clone())
  return records,snap
 with torch.inference_mode():
  for off in range(0,len(rows),16):
   cur=rows[off:off+16];p0=[r['original'] for r in cur];pe=[r['edited'] for r in cur];pc=[r['control'] for r in cur]
   x0=emb(p0);xe=emb(pe);xc=emb(pc);y0,z0=m.initial(len(cur))
   # Verify full stock forward equivalence once per batch, same native input/initial states.
   s=m(y0,z0,torch.tensor(p0,device='cuda')+1);f=forward_emb(y0,z0,x0)
   assert all(torch.equal(x,y) for x,y in zip(s,f))
   work['parity']+=len(cur)*cfg.h_cycles*(cfg.l_cycles+1)*cfg.layers*2
   old,states=trajectory(y0,z0,x0,p0,32,'native_old',ages=(8,16));cold,cstates=trajectory(y0,z0,xe,pe,16,'native_new',ages=tuple(range(1,17)))
   results=dict(offset=off,original=old,cold=cold,arms={})
   for age,(y,z) in states.items():
    for mode,yy,zz,x,pre,puzz in [
       ('warm',y,z,xe,None,pe),('reset_y',y0,z,xe,None,pe),('reset_z',y,z0,xe,None,pe),
       ('overdrive2',y,z,xe,x0+2*(xe-x0),pe),('overdrive4',y,z,xe,x0+4*(xe-x0),pe),('opposite',y,z,xe,x0-(xe-x0),pe),
       ('old_recall',y,z,x0,None,pe),('same_answer',y,z,xc,None,pc),
       ('same_answer_gain',y,z,xc,x0+2*(xc-x0),pc)]:
      rec,_=trajectory(yy,zz,x,puzz,16,mode,pre=pre,ref=cstates if puzz is pe else None)
      if mode=='old_recall':assert all(a['grid']==b['grid'] for a,b in zip(rec,old[age:age+16]))
      results['arms'][f'{age}_{mode}']=rec
   output['results'].append(results);save();print('batch',off+len(cur),'/',len(rows),flush=True)
 save()
if __name__=='__main__':main()
