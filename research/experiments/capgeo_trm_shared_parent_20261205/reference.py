"""Read only reviewed public TRM checkpoint, execute original inference definitions."""
import argparse,ast,dataclasses,json,time,math,os
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
from torch import nn
from safetensors.torch import load_file
from data import valid

def main():
 p=argparse.ArgumentParser();p.add_argument('--model',required=True);p.add_argument('--banks',required=True);p.add_argument('--out',required=True);a=p.parse_args();st=time.monotonic()
 src=Path(a.model);tree=ast.parse((src/'trm.py').read_text());allow={'Config','trunc_normal_','rms_norm','rotary','Linear','SwiGLU','Attention','Block','TRM'}
 # Definitions are verbatim AST from reviewed source; avoid executing upstream
 # training, download/upload, and publishing functions.
 defs=[node for node in tree.body if isinstance(node,(ast.ClassDef,ast.FunctionDef)) and node.name in allow];assert len(defs)==len(allow)
 env=dict(torch=torch,nn=nn,F=F,math=math,dataclass=dataclasses.dataclass,SEQ_LEN=81,VOCAB=11,FRONT=16,EXPANSION=4)
 exec(compile(ast.Module(body=defs,type_ignores=[]),str(src/'trm.py'),'exec'),env)
 cfg=env['Config'](**json.loads((src/'config.json').read_text()));model=env['TRM'](cfg,torch.bfloat16)
 model.load_state_dict(load_file(src/'model.safetensors'));model.cuda().eval()
 doc=json.loads(Path(a.banks).read_text());boards=doc['data']['public9']['boards']
 outputs=[]
 with torch.no_grad():
  for t in range(0,len(boards),8):
   raw=boards[t:t+8];chunk=torch.tensor(raw,device='cuda')+1;y,z=model.initial(len(chunk));steps=[]
   for i in range(cfg.halt_max_steps):
    y,z,logits,q=model(y,z,chunk);g=(logits.argmax(-1)-1).cpu().tolist();steps.append(dict(tick=i+1,grid=g,valid=[valid(v,b,9,3,3) for v,b in zip(g,raw)]))
   outputs.append(steps)
   print(t, sum(steps[-1]['valid']),flush=True)
 result=dict(job=os.environ['SLURM_JOB_ID'],source='jgalego/trm-sudoku-extreme@30156fa12589440ab3c89ac2de1472e49335a8aa',params=sum(v.numel() for v in model.parameters()),
  scores=[sum(sum(b[t]['valid']) for b in outputs) for t in range(cfg.halt_max_steps)],outputs=outputs,seconds=time.monotonic()-st)
 Path(a.out).write_text(json.dumps(result,separators=(',',':'))+'\n')
if __name__=='__main__':main()
