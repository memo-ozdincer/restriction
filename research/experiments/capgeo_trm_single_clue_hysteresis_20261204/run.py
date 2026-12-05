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
  for off in range(0,len(rows),16):
   cur=rows[off:off+16];p0=[r['original'] for r in cur];pe=[r['edited'] for r in cur];pc=[r['control'] for r in cur]
   x0=emb(p0);xe=emb(pe);xc=emb(pc);y0,z0=m.initial(len(cur))
   # Verify full stock forward equivalence once per batch, same native input/initial states.
   s=m(y0,z0,torch.tensor(p0,device='cuda')+1);f=forward_emb(y0,z0,x0)
   assert all(torch.equal(x,y) for x,y in zip(s,f))
   work['parity']+=len(cur)*cfg.h_cycles*(cfg.l_cycles+1)*cfg.layers*2
   old,states=trajectory(y0,z0,x0,p0,32,'native_old',ages=(16,));cold,cstates=trajectory(y0,z0,xe,pe,16,'native_new',ages=tuple(range(1,17)))
   results=dict(offset=off,original=old,cold=cold,arms={})
   age=16;y,z=states[age]
   old_grid=old[age-1]['grid'];mask=torch.zeros(y.shape[:2],dtype=torch.bool,device=y.device)
   fillmask=torch.zeros_like(mask);givemask=torch.zeros_like(mask)
   for i,r in enumerate(cur):
    j=r['edit_index'];nr=j//9;nc=j%9;box=lambda k:k//27*3+(k%9)//3
    for k in range(81):
     if not pe[i][k]:fillmask[i,16+k]=True
     if k==j:givemask[i,16+k]=True
     if k==j or (old_grid[i][k]==r['new_digit'] and (k//9==nr or k%9==nc or box(k)==box(j))):mask[i,16+k]=True
   selected=torch.where(mask[:,:,None],y0,y)
   # All branches have same number of future recurrent steps and native model data path.
   methods=[
       ('warm',y,z,xe,None,pe),('reset_y',y0,z,xe,None,pe),('reset_z',y,z0,xe,None,pe),
       ('overdrive2',y,z,xe,x0+2*(xe-x0),pe),('overdrive4',y,z,xe,x0+4*(xe-x0),pe),('opposite',y,z,xe,x0-(xe-x0),pe),
       ('selective_reset_y',selected,z,xe,None,pe),('selective_plus_gain4',selected,z,xe,x0+4*(xe-x0),pe),
       ('old_recall',y,z,x0,None,pe),('same_answer',y,z,xc,None,pc),
       ('same_answer_gain2',y,z,xc,x0+2*(xc-x0),pc),('same_answer_gain4',y,z,xc,x0+4*(xc-x0),pc)]
   for seed in (604521,604522,604523):
       # GAR v2 Appendix A: fresh isotropic directions per fillable cell, norm of initial y.
       # Common random vectors in all reset/continuation comparisons, new seed per draw.
       gen=torch.Generator(device='cuda').manual_seed(seed+off*100)
       rnd=torch.randn(y.shape,generator=gen,device=y.device)
       rnd=(rnd/rnd.norm(dim=-1,keepdim=True)*y0.float().norm(dim=-1,keepdim=True)).to(y.dtype)
       yy_warm=torch.where(fillmask[:,:,None],rnd,y);yy_cold=torch.where(fillmask[:,:,None],rnd,y0)
       yy_edit=torch.where(givemask[:,:,None],y0,yy_warm)
       methods += [(f'gar_warm_{seed}',yy_warm,z,xe,None,pe),(f'gar_cold_{seed}',yy_cold,z0,xe,None,pe),(f'gar_dynamic_{seed}',yy_edit,z,xe,None,pe)]
   results['selective_reset_count']=mask.sum(1).cpu().tolist()
   for mode,yy,zz,x,pre,puzz in methods:
       rec,_=trajectory(yy,zz,x,puzz,16,mode,pre=pre,ref=cstates if puzz is pe else None)
       if mode=='old_recall':assert all(a['grid']==b['grid'] for a,b in zip(rec,old[age:age+16]))
       results['arms'][f'{age}_{mode}']=rec
   output['results'].append(results);save();print('batch',off+len(cur),'/',len(rows),flush=True)
 save()
if __name__=='__main__':main()
