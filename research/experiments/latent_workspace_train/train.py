import argparse
from collections import Counter
import hashlib
import json
import math
import os
from pathlib import Path
import random
import time

import torch
from torch import nn
from torch.nn import functional as F
from transformers import AutoModelForCausalLM,AutoTokenizer
import data

MODEL='/scratch/memoozd/rrl/latent-app-ouro-20261203/ouro'
DEVICE='cuda'
GROUP=32
BATCH=8
STEPS=192
def install(model):
    model.requires_grad_(False)
    weights={}
    for i,layer in enumerate(model.model.layers):
        for name in ('q_proj','v_proj'):
            module=getattr(layer.self_attn,name)
            a=nn.Parameter(torch.empty(8,module.in_features,device=module.weight.device,dtype=torch.float32))
            b=nn.Parameter(torch.zeros(module.out_features,8,device=a.device,dtype=torch.float32))
            nn.init.kaiming_uniform_(a,a=math.sqrt(5))
            module.register_parameter('lora_a',a)
            module.register_parameter('lora_b',b)
            weights[f'{i}.{name}.a']=a
            weights[f'{i}.{name}.b']=b
            def residual(m,args,out):
                x=args[0]
                z=F.linear(F.linear(x,m.lora_a.to(x.dtype)),m.lora_b.to(x.dtype))
                return out+z
            module.register_forward_hook(residual)
    return weights

def pack(tok,c,v,j,a):
    demo,src,slots,q=data.prompt(c,v,j,a)
    enc=lambda s:tok.encode(s,add_special_tokens=False)
    prefix=[enc(demo),enc(demo+src),enc(demo+src+slots)]
    ids=enc(demo+src+slots+q)
    assert all(ids[:len(p)]==p for p in prefix)
    y=c['states'][v][j]+a
    digit=enc(str(y))
    assert len(digit)==1 and enc(demo+src+slots+q+str(y))==ids+digit
    return dict(id=c['id'],version=v,var=j,add=a,answer=y,label=digit[0],
                ids=ids,edges=[len(p) for p in prefix])

def logits(model,examples,vis):
    n=max(len(z['ids']) for z in examples)
    ids=torch.tensor([z['ids']+[0]*(n-len(z['ids'])) for z in examples],device=DEVICE)
    neg=torch.finfo(torch.bfloat16).min
    m=torch.triu(torch.full((n,n),neg,device=DEVICE,dtype=torch.bfloat16),diagonal=1)
    m=m.expand(len(examples),1,-1,-1).clone()
    if vis!='full':
        for i,z in enumerate(examples):
            first,sep,q=z['edges']
            if isinstance(vis,float):
                m[i,:,q:,first:sep]=vis
            else:
                m[i,:,q:,first:(sep if vis=='sealed' else q)]=neg
    endpoints=torch.tensor([len(z['ids'])-1 for z in examples],device=DEVICE)
    pos,back=endpoints.unique(sorted=True,return_inverse=True)
    out=model(ids,attention_mask={'full_attention':m},use_cache=False,logits_to_keep=pos).logits
    return out[torch.arange(len(examples),device=DEVICE),back].float()

@torch.no_grad()
def evaluate(model,tok,banks,arm,step,vislist,splits):
    digits=[tok.encode(str(i),add_special_tokens=False)[0] for i in range(10)]
    path=Path(f'eval-{arm}-{step}.jsonl')
    with path.open('w') as f:
        for split in splits:
            for vis in vislist:
                bank=banks[split]
                for i in range(0,len(bank),12):
                    ex=bank[i:i+12]
                    lg=logits(model,ex,vis)
                    ps=lg.softmax(1)
                    top=lg.argmax(1).tolist()
                    ds=lg[:,digits].argmax(1).tolist()
                    for ix,z in enumerate(ex):
                        row={k:z[k] for k in ('id','version','var','add','answer')}
                        row.update(arm=arm,step=step,visibility=vis,split=split,top=tok.decode([top[ix]]),
                                   correct=top[ix]==z['label'],digit=ds[ix],p=ps[ix,z['label']].item())
                        f.write(json.dumps(row)+'\n')

def samples(lg,ex,gen):
    lp=lg.log_softmax(1)
    with torch.no_grad():
        actions=torch.multinomial(lp.exp(),GROUP,replacement=True,generator=gen)
        correct=actions==torch.tensor([z['label'] for z in ex],device=DEVICE)[:,None]
        r=correct.float()
        adv=(r-r.mean(1,keepdim=True))/r.std(1,unbiased=False,keepdim=True).clamp_min(1e-8)
    return -(lp.gather(1,actions)*adv).mean(),actions,r

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('arm',choices=['full','sealed'])
    arm=parser.parse_args().arm
    start=time.monotonic()
    torch.manual_seed(483)
    tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(MODEL,trust_remote_code=True,local_files_only=True,
            torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    trainables=install(model)
    raw={k:json.loads(Path(k+'.json').read_text()) for k in ('train','dev','test')}
    banks={k:[pack(tok,c,v,j,a) for c in raw[k] for v in (0,1) for j in range(3) for a in (0,1,2)]
           for k in ('test','dev')}
    rng=random.Random(120344)
    train=[pack(tok,rng.choice(raw['train']),rng.randrange(2),rng.randrange(3),rng.randrange(2))
           for _ in range(64+BATCH*STEPS)]
    manifest=dict(arm=arm,hardware=torch.cuda.get_device_name(),torch=torch.__version__,job=os.environ['SLURM_JOB_ID'],
                  data_sha={k:hashlib.sha256(Path(k+'.json').read_bytes()).hexdigest() for k in raw},
                  trainable=sum(x.numel() for x in trainables.values()),steps=STEPS,seed=483,
                  stream=hashlib.sha256(json.dumps(train).encode()).hexdigest(),optimizer='AdamW',
                  lr=2e-4,group=GROUP,batch=BATCH,checkpoint='last',visible=arm)
    if arm=='full':
        evaluate(model,tok,banks,'base',0,('full','sealed','blind'),('test','dev'))
    gen=torch.Generator(device=DEVICE).manual_seed(8316)
    optimizer=torch.optim.AdamW(trainables.values(),lr=2e-4,weight_decay=0)
    with open(f'rollouts-{arm}.jsonl','w',buffering=1) as out:
        for step in range(-7,STEPS+1):
            i=(step+7)*BATCH
            ex=train[i:i+BATCH]
            with torch.set_grad_enabled(step>0):
                lg=logits(model,ex,arm)
                loss,actions,r=samples(lg,ex,gen)
            count=r.sum(1)
            mixed=int(((count>0)&(count<GROUP)).sum())
            norm=0.
            if step>0 and mixed:
                optimizer.zero_grad(set_to_none=True)
                loss.backward()
                norm=float(torch.nn.utils.clip_grad_norm_(trainables.values(),1.,error_if_nonfinite=True))
                optimizer.step()
            record=dict(step=step,mixed=mixed,hits=int(r.sum()),norm=norm,seconds=time.monotonic()-start,
                        cases=[{k:z[k] for k in ('id','version','var','add','label')} for z in ex],
                        actions=actions.tolist(),p=lg.detach().softmax(1)[torch.arange(BATCH),[z['label'] for z in ex]].tolist())
            out.write(json.dumps(record,separators=(',',':'))+'\n')
            if step in (0,32,96,192):
                print(arm,step,mixed,int(r.sum()),round(record['seconds'],1),flush=True)
            if step in (32,96,192):
                torch.save(dict(adapters={k:v.detach().cpu() for k,v in trainables.items()},step=step,arm=arm),
                           f'{arm}-{step}.pt')
                evaluate(model,tok,banks,arm,step,('full','sealed','blind') if step==192 else (arm,),
                         ('dev','test') if step==192 else ('dev',))
    manifest.update(seconds=time.monotonic()-start,peak_bytes=torch.cuda.max_memory_allocated())
    Path(f'manifest-{arm}.json').write_text(json.dumps(manifest,indent=2)+'\n')

if __name__=='__main__':
    main()
