import gzip
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM,AutoTokenizer

HERE=Path(__file__).resolve().parent
PHASE=HERE.parent
sys.path.insert(0,str(PHASE))
import train

def read(path):
    return json.loads(path.read_text())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def examples(tok):
    result=[]
    for family in read(HERE/'cases.json'):
        for depth in ('short','deep'):
            for live in ('live','dead'):
                case=family[depth][live]
                for add in (0,1,2):
                    result.append(make_pair(tok,dict(id=family['id'],**case),family['target'],add,
                                dict(panel='new',id=family['id'],length=family['n'],depth=depth,status=live,add=add)))
    prior={s:read(PHASE/f'{s}.json') for s in ['dev','test']}
    for split,i,j,a in read(HERE/'old_blind.json'):
        result.append(make_pair(tok,prior[split][i],j,a,dict(panel='prior_blind',split=split,id=i,var=j,add=a)))
    return result

def make_pair(tok,case,j,a,meta):
    ex=[train.pack(tok,case,v,j,a) for v in (0,1)]
    assert ex[0]['edges']==ex[1]['edges'] and len(ex[0]['ids'])==len(ex[1]['ids'])
    assert sum(u!=v for u,v in zip(ex[0]['ids'],ex[1]['ids']))==1
    return dict(meta=meta,ex=ex,eligible=('blind',) if meta['panel']=='prior_blind' else ('full','sealed','blind'))

@torch.inference_mode()
def evaluate(model,tok,bank,arm):
    records=[]
    digits=[tok.encode(str(i),add_special_tokens=False)[0] for i in range(10)]
    for vis in ('full','sealed','blind'):
        batches={}
        for row in bank:
            if vis not in row['eligible']:
                continue
            count=len(row['ex'][0]['ids'])
            batches.setdefault(count,[]).append(row)
        for grouped in batches.values():
            for start in range(0,len(grouped),4):
                group=grouped[start:start+4]
                entries=[ex for row in group for ex in (row['ex'][0],row['ex'][1],row['ex'][1],row['ex'][0])]
                logits=train.logits(model,entries,vis).reshape(len(group),4,-1)
                d=logits[:,:,digits].tolist()
                for nr,(pair,scores) in enumerate(zip(group,logits)):
                    top=scores.argmax(1).tolist()
                    true=[a['answer'] for a in pair['ex']]
                    dup=float(torch.max(torch.stack([(scores[0]-scores[3]).abs().max(),(scores[1]-scores[2]).abs().max()])))
                    diff=float((scores[0]-scores[1]).abs().max())
                    records.append(dict(**pair['meta'],arm=arm,vis=vis,answer=true,
                                    top_id=top,top=[tok.decode([i]) for i in top],
                                    correct=[top[i]==pair['ex'][i]['label'] for i in range(2)],
                                    digit_logits=d[nr],max_duplicate_delta=dup,max_pair_delta=diff,
                                    batch=len(entries),tokens=len(pair['ex'][0]['ids'])))
    return records

def main():
    start=time.monotonic()
    tok=AutoTokenizer.from_pretrained(train.MODEL,local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(train.MODEL,trust_remote_code=True,local_files_only=True,
        torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    weights=train.install(model)
    bank=examples(tok)
    rows=[]
    ckpts={}
    for arm in ['base','full','sealed']:
        if arm!='base':
            f=PHASE/f'{arm}-192.pt'
            ckpts[arm]=digest(f)
            state=torch.load(f,map_location='cpu',weights_only=True)
            assert state['step']==192 and state['arm']==arm and set(state['adapters'])==set(weights)
            with torch.no_grad():
                for k,w in weights.items():
                    w.copy_(state['adapters'][k])
        rows.extend(evaluate(model,tok,bank,arm))
        print(arm,len(rows),round(time.monotonic()-start,2),flush=True)
    raw=dict(rows=rows,checkpoints=ckpts,fixture=digest(HERE/'cases.json'),train_sha=digest(PHASE/'train.py'),
             torch=torch.__version__,device=torch.cuda.get_device_name(),job=os.environ['SLURM_JOB_ID'],
             elapsed=time.monotonic()-start,peak_bytes=torch.cuda.max_memory_allocated())
    with gzip.GzipFile(HERE/'raw.json.gz','wb',mtime=0) as f:
        f.write(json.dumps(raw,separators=(',',':')).encode())

if __name__=='__main__':
    main()
