from collections import Counter
from pathlib import Path
import json
import os
import time
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer

DEMO=">>> a = 2\n>>> b = a\n>>> print(b + 2)\n4\n>>> b = 3\n>>> a = b\n>>> a = 5\n>>> print(a + 1)\n6\n"
COMMENT="# End of assignments.\n"

def forward(model,ids,first,sep,query,arm):
    calls=[]
    def mask(module,args,kwargs):
        old=kwargs['attention_mask']
        stop={'sealed':sep,'blind':query,'last':query-1}[arm]
        assert old.shape[-2:]==(ids.shape[1],ids.shape[1])
        new=old.clone()
        new[...,query:,first:stop]=torch.finfo(old.dtype).min
        calls.append(kwargs['current_ut'])
        return args,dict(kwargs,attention_mask=new)
    handles=[]
    if arm!='native':
        handles=[layer.self_attn.register_forward_pre_hook(mask,with_kwargs=True) for layer in model.model.layers]
    try:
        logits=model(input_ids=ids,use_cache=False,logits_to_keep=1).logits[:,-1,:].float()
    finally:
        for h in handles:
            h.remove()
    if handles:
        assert Counter(calls)=={i:len(model.model.layers) for i in range(4)}
    return logits

def main():
    start=time.time()
    weights=Path('/scratch/memoozd/rrl/latent-app-ouro-20261203/ouro')
    tok=AutoTokenizer.from_pretrained(weights,local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(weights,trust_remote_code=True,local_files_only=True,torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    def enc(s):
        return tok.encode(s,add_special_tokens=False)
    rows=[]
    with torch.inference_mode():
        for src,dst in [('x','y'),('y','x')]:
            for left,right in [(1,4),(5,2),(2,6),(3,5)]:
                for overwrite in (False,True):
                    for target in [src,dst]:
                        for add in (1,2):
                            fixed=next(i for i in [4,3,2] if i not in (left,right))
                            query=f'>>> print({target} + {add})\n'
                            prefixes=[]
                            expected=[]
                            for v in (left,right):
                                rhs=str(fixed) if overwrite else dst
                                prefixes.append(f'>>> {src} = {v}\n>>> {dst} = {src}\n>>> {dst} = {rhs}\n')
                                expected.append((fixed if overwrite and target==dst else v)+add)
                            lengths=[len(enc(DEMO)),len(enc(DEMO+prefixes[0])),len(enc(DEMO+prefixes[0]+COMMENT))]
                            sequences=[enc(DEMO+p+COMMENT+query) for p in prefixes]
                            first,sep,q=lengths
                            ids=torch.tensor(sequences,device='cuda')
                            for seq,p,truth in zip(sequences,prefixes,expected):
                                assert enc(DEMO+p+COMMENT+query+str(truth))==seq+enc(str(truth))
                                assert seq[:first]==enc(DEMO) and seq[:sep]==enc(DEMO+p) and seq[:q]==enc(DEMO+p+COMMENT)
                            assert torch.equal(ids[0,sep:],ids[1,sep:]) and (ids[0]!=ids[1]).sum().item()==1
                            row=dict(src=src,dst=dst,edit=[left,right],overwrite=overwrite,target=target,add=add,
                                     expected=expected,programs=prefixes,question=query,boundaries=lengths,slots=q-sep)
                            for arm in ('native','sealed','blind','last'):
                                logits=forward(model,ids,first,sep,q,arm)
                                if arm=='blind':
                                    assert torch.equal(logits[0],logits[1]),'program leakage'
                                row[arm]=[tok.decode([t]) for t in logits.argmax(1).tolist()]
                                row[arm+'_digits']=logits[:,[enc(str(d))[0] for d in range(10)]].tolist()
                            rows.append(row)
    result=dict(rows=rows,seconds=time.time()-start,job=os.environ['SLURM_JOB_ID'],gpu=torch.cuda.get_device_name(),torch=torch.__version__,comment=COMMENT,demo=DEMO)
    Path('raw.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
    print('Completed pairs',len(rows),'seconds',result['seconds'])
if __name__=='__main__':
    main()
