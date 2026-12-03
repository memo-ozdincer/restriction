"""Identical conditional continuations, with hard-only endpoint evaluation."""
import hashlib
import json
from pathlib import Path
import random
import sys
import time

import torch
from transformers import AutoModelForCausalLM,AutoTokenizer
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import train

def scheduled(step,arm):
    if arm=='ordinary':return 'full'
    if arm=='gradual' and step<=128:return -16*(step-1)/127
    return 'sealed'

def main():
    tok=AutoTokenizer.from_pretrained(train.MODEL,local_files_only=True)
    torch.manual_seed(481)
    model=AutoModelForCausalLM.from_pretrained(train.MODEL,trust_remote_code=True,local_files_only=True,
            torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    params=train.install(model)
    train_cases=json.loads(Path('train.json').read_text())
    test_cases=json.loads(Path('test.json').read_text())
    rng=random.Random(788015)
    stream=[train.pack(tok,rng.choice(train_cases),rng.randrange(2),rng.randrange(3),rng.randrange(2))
            for _ in range(train.BATCH*train.STEPS)]
    test=[train.pack(tok,c,v,j,a) for c in test_cases for j in range(3) for a in range(3) for v in range(2)]
    for arm in ['abrupt','gradual','more-sealed','ordinary']:
        seedarm='sealed' if arm=='more-sealed' else 'full'
        saved=torch.load(seedarm+'-192.pt',weights_only=True,map_location='cpu')
        with torch.no_grad():
            for key,v in params.items():v.copy_(saved['adapters'][key])
        opt=torch.optim.AdamW(params.values(),lr=2e-4,weight_decay=0)
        gen=torch.Generator(device='cuda').manual_seed(99201)
        start=time.monotonic()
        with open('continuation/rollouts-'+arm+'.jsonl','w',buffering=1) as f:
            for t in range(1,train.STEPS+1):
                ex=stream[(t-1)*train.BATCH:t*train.BATCH]
                vis=scheduled(t,arm)
                lg=train.logits(model,ex,vis)
                loss,actions,r=train.samples(lg,ex,gen)
                mixed=int(((r.sum(1)>0)&(r.sum(1)<train.GROUP)).sum())
                if mixed:
                    opt.zero_grad(set_to_none=True)
                    loss.backward()
                    torch.nn.utils.clip_grad_norm_(params.values(),1.,error_if_nonfinite=True)
                    opt.step()
                f.write(json.dumps(dict(t=t,vis=vis,mixed=mixed,hits=int(r.sum()),actions=actions.tolist(),
                      inputs=[[z[k] for k in ('id','version','var','add','label')] for z in ex]))+'\n')
        with torch.no_grad():
            for i in range(0,len(test),12):
                l=train.logits(model,test[i:i+12],'blind')
                assert torch.equal(l[::2],l[1::2]),'blind paired inputs differ'
        train.evaluate(model,tok,{'test':test},'stage2-'+arm,384,('full','sealed','blind'),('test',))
        torch.save(dict(adapters={k:p.detach().cpu() for k,p in params.items()},arm=arm),
                   'continuation/'+arm+'-384.pt')
        print(arm,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':
    main()
