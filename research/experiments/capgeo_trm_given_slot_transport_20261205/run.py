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
  # Fit only from known given digits on disjoint official train roots, and all model outputs
  # are included regardless of their puzzle-level correctness.
  train=json.loads(Path('train_roots.json').read_text())['data']['public9']['boards']
  sums_y=torch.zeros((81,10,cfg.hidden_size),device='cuda');sums_z=torch.zeros_like(sums_y);counts=torch.zeros((81,10),dtype=torch.long,device='cuda')
  for off in range(0,len(train),32):
   batch=train[off:off+32];xb=emb(batch);yy,zz=m.initial(len(batch));rope=None if cfg.mlp_t else (m.rope_cos,m.rope_sin)
   for _ in range(16):yy,zz,l,q=forward_emb(yy,zz,xb);work['fit']+=len(batch)*cfg.h_cycles*(cfg.l_cycles+1)*cfg.layers
   for i,b in enumerate(batch):
    for j,v in enumerate(b):
     if v:
      sums_y[j,v]+=yy[i,16+j].float();sums_z[j,v]+=zz[i,16+j].float();counts[j,v]+=1
  means_y=sums_y/counts[:,:,None].clamp_min(1);means_z=sums_z/counts[:,:,None].clamp_min(1)
  global_y=sums_y.sum(0)/counts.sum(0)[:,None].clamp_min(1);global_z=sums_z.sum(0)/counts.sum(0)[:,None].clamp_min(1)
  output['fit']={'n':len(train),'counts':counts.cpu().tolist(),'missing':int((counts[:,1:]==0).sum()),'global_counts':counts.sum(0).cpu().tolist()}
  # every position/digit known-label template is scored by frozen readout, no fitting by test.
  py=m.lm_head(means_y.to(torch.bfloat16)).argmax(-1)-1
  output['fit']['template_decode_correct']=int(((py==torch.arange(10,device='cuda')[None,:])&(counts>0)).sum())
  for off in range(0,len(rows),16):
   cur=rows[off:off+16];p0=[r['original'] for r in cur];pe=[r['edited'] for r in cur];pc=[r['control'] for r in cur]
   x0=emb(p0);xe=emb(pe);xc=emb(pc);y0,z0=m.initial(len(cur));old,states=trajectory(y0,z0,x0,p0,32,'native_old',ages=(16,));cold,cstates=trajectory(y0,z0,xe,pe,16,'native_new',ages=tuple(range(1,17)));y,z=states[16]
   gen=torch.Generator(device='cuda').manual_seed(604535+off*100)
   fillmask=torch.zeros(y.shape[:2],dtype=torch.bool,device='cuda')
   for i,r in enumerate(cur):
    for j in range(81):
     if pe[i][j]==0:fillmask[i,16+j]=True
   rnd=torch.randn(y.shape,generator=gen,device='cuda');rnd=(rnd/rnd.norm(dim=-1,keepdim=True)*y0.float().norm(dim=-1,keepdim=True)).to(y.dtype)
   gar_warm=torch.where(fillmask[:,:,None],rnd,y);gar_cold=torch.where(fillmask[:,:,None],rnd,y0)
   yn=y.clone();zo=z.clone();yo=y.clone();zr=z.clone();yi=y.clone();yr=y.clone();zs=z.clone();yr_old=y.clone();yi_ctrl=y.clone()
   gnew=gar_warm.clone();gold=gar_warm.clone();grand=gar_warm.clone();ginit=gar_warm.clone();fall=0
   new_templates=[];old_decoded=[];new_decoded=[]
   for i,r in enumerate(cur):
    j=r['edit_index'];oldv=r['old_digit'];newv=r['new_digit']
    def tmpl(M,G,v):return (M[j,v] if counts[j,v]>0 else G[v]).to(y.dtype)
    nt=tmpl(means_y,global_y,newv);ot=tmpl(means_y,global_y,oldv);zt=tmpl(means_z,global_z,newv);fall+=int(counts[j,newv]==0)
    target=y[i,16+j];d=(nt-target).float();ra=torch.randn(target.shape,generator=gen,device='cuda');rand=(target.float()+d.norm()*ra/ra.norm()).to(y.dtype)
    yn[i,16+j]=nt;yo[i,16+j]=ot;zo[i,16+j]=zt;yi[i,16+j]=y0[i,16+j];yr[i,16+j]=rand
    gnew[i,16+j]=nt;gold[i,16+j]=ot;grand[i,16+j]=rand;ginit[i,16+j]=y0[i,16+j]
    # unchanged clue addition: known existing solution digit, input clue, not gold injected.
    k=r['control_index'];dval=pc[i][k];yi_ctrl[i,16+k]=(means_y[k,dval] if counts[k,dval]>0 else global_y[dval]).to(y.dtype)
    new_decoded.append(int(m.lm_head(nt).argmax())-1);old_decoded.append(int(m.lm_head(ot).argmax())-1)
   result=dict(offset=off,original=old,cold=cold,arms={},fallback=fall,new_template_digit=new_decoded,old_template_digit=old_decoded)
   methods=[('warm',y,z,xe,pe),('y_new_template',yn,z,xe,pe),('y_old_template',yo,z,xe,pe),('y_random',yr,z,xe,pe),('y_init',yi,z,xe,pe),('z_new_template',y,zo,xe,pe),('yz_new_template',yn,zo,xe,pe),
            ('gar_warm',gar_warm,z,xe,pe),('gar_cold',gar_cold,z0,xe,pe),('gar_y_new_template',gnew,z,xe,pe),('gar_y_old_template',gold,z,xe,pe),('gar_y_random',grand,z,xe,pe),('gar_y_init',ginit,z,xe,pe),
            ('same_answer',y,z,xc,pc),('same_answer_template',yi_ctrl,z,xc,pc),('old_recall',y,z,x0,p0)]
   for mode,yy,zz,xx,puzzle in methods:
    rec,_=trajectory(yy,zz,xx,puzzle,16,mode,ref=cstates if puzzle is pe else None)
    if mode=='old_recall':assert all(a['grid']==b['grid'] for a,b in zip(rec,old[16:32]))
    result['arms'][f'16_{mode}']=rec
   output['results'].append(result);save();print('batch',off+len(cur),'/',len(rows),flush=True)
 save()
if __name__=='__main__':main()
