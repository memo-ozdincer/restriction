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
 doc=json.loads(Path(a.banks).read_text());rows=doc['rows'];work=collections.Counter()
 assert len(rows)>0 and all(sum(x!=y for x,y in zip(r['original'],r['edited']))==1 and r['hist_old']!=r['hist_new'] and r['n_solution_edits']>0 for r in rows)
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
  # First pass compute all ambiguous parents in fixed bank order (no child label known).
  all_parents=[]
  for off in range(0,len(rows),16):
   cur=rows[off:off+16];parent=[]
   for r in cur:
    p=r['original'].copy();p[r['edit_index']]=0;assert p==[0 if j==r['edit_index'] else x for j,x in enumerate(r['edited'])];parent.append(p)
   x=emb(parent);y0,z0=m.initial(len(cur));rec,states=trajectory(y0,z0,x,parent,8,'parent',ages=(2,8))
   all_parents.append(dict(offset=off,parent=parent,rec=rec,states=states))
  pool={age:(torch.cat([b['states'][age][0] for b in all_parents]),torch.cat([b['states'][age][1] for b in all_parents])) for age in (2,8)}
  for block in all_parents:
   off=block['offset'];cur=rows[off:off+len(block['parent'])];n=len(cur)
   # Each parent may resolve either child. Keep both order-fixed branches and shared states.
   child=[x for r in cur for x in (r['original'],r['edited'])];par=[x for q in block['parent'] for x in (q,q)];xp=emb(par);xc=emb(child);y0,z0=m.initial(2*n)
   # exact stock parity checked at one native step, no hidden intervention.
   ref=m(y0,z0,torch.tensor(child,device='cuda')+1);ff=forward_emb(y0,z0,xc);assert all(torch.equal(x,y) for x,y in zip(ref,ff))
   work['parity']+=2*len(child)*cfg.h_cycles*(cfg.l_cycles+1)*cfg.layers
   cold,cstates=trajectory(y0,z0,xc,child,16,'cold',ages=tuple(range(1,17)))
   # Common random isotropic blank y positions for each child, paired across dynamic and cold.
   fillmask=torch.zeros(y0.shape[:2],dtype=torch.bool,device=y0.device);givemask=torch.zeros_like(fillmask)
   for i,r in enumerate(cur):
    for j in (2*i,2*i+1):
     for k in range(81):
      if not child[j][k]:fillmask[j,16+k]=True
      if k==r['edit_index']:givemask[j,16+k]=True
   gen=torch.Generator(device='cuda').manual_seed(604525+off*100)
   rnd=torch.randn(y0.shape,generator=gen,device=y0.device);rnd=(rnd/rnd.norm(dim=-1,keepdim=True)*y0.float().norm(dim=-1,keepdim=True)).to(y0.dtype)
   cold_y=torch.where(fillmask[:,:,None],rnd,y0);gar_cold,_=trajectory(cold_y,z0,xc,child,16,'cold_gar',ref=cstates)
   result=dict(offset=off,parent=block['rec'],cold=cold,cold_gar=gar_cold,arms={})
   for age in (2,8):
    y,z=block['states'][age];y=y.repeat_interleave(2,0);z=z.repeat_interleave(2,0)
    idx=[(off+i+1)%len(rows) for i in range(n)]
    z_shuf=pool[age][1][idx].repeat_interleave(2,0)
    parent_grid=block['rec'][age-1]['grid'];result[f'{age}_already_valid']=[valid(parent_grid[i//2],child[i],9,3,3) for i in range(len(child))]
    given_reset=torch.where(givemask[:,:,None],y0,y)
    gar_warm=torch.where(fillmask[:,:,None],rnd,y);gar_dyn=torch.where(givemask[:,:,None],y0,gar_warm)
    methods=[('warm',y,z,None),('new_given_reset',given_reset,z,None),
             ('gar_warm',gar_warm,z,None),('gar_dynamic',gar_dyn,z,None),('gar_dynamic_shuf_z',gar_dyn,z_shuf,None),
             ('reset_y',y0,z,None),('reset_y_shuf_z',y0,z_shuf,None),('gain4',y,z,xp+4*(xc-xp))]
    for mode,yy,zz,pre in methods:
     rr,_=trajectory(yy,zz,xc,child,16,mode,pre=pre,ref=cstates);result['arms'][f'{age}_{mode}']=rr
   output['results'].append(result);save();print('batch',off+n,'/',len(rows),flush=True)
 save()
if __name__=='__main__':main()
