import gzip, json, os, time
from collections import defaultdict
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from run import MODEL, TRAIN, HERE, consume, prefill, without_source, program, logits_data
from train import install

def main():
    started=time.monotonic()
    raw=json.load(gzip.open(HERE/'raw.json.gz','rt'))
    model=AutoModelForCausalLM.from_pretrained(MODEL,local_files_only=True,trust_remote_code=True,
            torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
    digit_ids=[tok.encode(str(i),add_special_tokens=False)[0] for i in range(10)]
    cases=json.loads((TRAIN/'test.json').read_text())
    trainables=None
    corrections={}
    for experiment in raw['outputs']:
        arm=experiment['adapter']
        if arm!='base':
            if trainables is None:
                trainables=install(model)
            weights=torch.load(TRAIN/f'{arm}-192.pt',map_location='cpu',weights_only=True)['adapters']
            with torch.no_grad():
                for k,param in trainables.items():
                    param.copy_(weights[k])
        by_key={(x['id'],x['ver'],x['name'],x['offset']):x for x in experiment['rows']}
        rows=[]
        with torch.inference_mode():
            for case in cases:
                for v in range(2):
                    ids,demo,sep,qs=program(tok,case,v)
                    intact=prefill(model,ids,demo,sep)
                    compact=without_source(intact)
                    plain=prefill(model,ids[:sep],demo,sep)
                    groups=defaultdict(list)
                    for q in qs:
                        groups[len(q['question'])].append(q)
                    for group in groups.values():
                        suffix=[x['question'] for x in group]
                        out={'ordinary':consume(model,intact,suffix,False),'ordinary_no_slots':consume(model,plain,suffix,False),
                             'sealed_full':consume(model,intact,suffix,True),'sealed_compact':consume(model,compact,suffix,False)}
                        scores={k:logits_data(t,group,digit_ids) for k,t in out.items()}
                        for i,q in enumerate(group):
                            key=(case['id'],v,q['name'],q['offset'])
                            old=by_key[key]['scores']
                            assert all(scores[k][i]==old[k] for k in out),key
                            corrected={}
                            for k,t in out.items():
                                z=t[i]
                                top=int(z.argmax())
                                corrected[k]={'top':top,'ties':int((z==z[top]).sum())}
                            rows.append(dict(key=key,choices=corrected))
                    del intact,compact,plain
        corrections[arm]=rows
    with gzip.open(HERE/'argmax.json.gz','wt') as f:
        json.dump(dict(job=os.environ['SLURM_JOB_ID'],seconds=time.monotonic()-started,rows=corrections),f,separators=(',',':'))

if __name__=='__main__':
    main()
