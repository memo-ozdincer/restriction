"""Native repeated query and explicit notes using the released Ouro cache."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import time
import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer

DEMO = (">>> p = 2\n>>> q = 4\n>>> r = 3\n>>> print(p, q, r)\n2 4 3\n"
        ">>> print(q + 1)\n5\n>>> print(r)\n3\n")

def main():
    start=time.monotonic()
    tok=AutoTokenizer.from_pretrained(sys.argv[1],local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(sys.argv[1],trust_remote_code=True,local_files_only=True,
                    torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    torch.manual_seed(93217)
    enc=lambda s: tok.encode(s,add_special_tokens=False)
    digit_ids=[enc(str(i)) for i in range(10)]
    assert all(len(a)==1 for a in digit_ids)
    digit_ids=[a[0] for a in digit_ids]
    counts={'prefill_tokens':0,'queried_tokens':0,'note_decode_tokens':0,'calls':0}
    def tensor(ids):
        return torch.tensor(ids,dtype=torch.long,device='cuda')
    def forward(input_ids,cache=None,cache_output=True):
        counts['calls']+=1
        kwargs = {}
        if cache is not None:
            length = input_ids.shape[1]
            past = cache.get_seq_length()
            rows = torch.arange(past, past+length, device=input_ids.device)
            columns = torch.arange(past+length, device=input_ids.device)
            forbidden = columns[None, :] > rows[:, None]
            mask = torch.zeros((length, past+length), device=input_ids.device, dtype=model.dtype)
            mask.masked_fill_(forbidden, torch.finfo(model.dtype).min)
            kwargs['attention_mask'] = {'full_attention': mask[None, None, :, :]}
        return model(input_ids=input_ids,use_cache=cache_output,past_key_values=cache,
                     logits_to_keep=1,**kwargs)
    def fork(cache,n):
        other=type(cache)(cache.max_cache_size)
        other._seen_tokens=cache._seen_tokens
        other.key_cache=[k.expand(n,-1,-1,-1) if k is not None else None for k in cache.key_cache]
        other.value_cache=[v.expand(n,-1,-1,-1) if v is not None else None for v in cache.value_cache]
        return other
    def prefill(prefix):
        ids=enc(prefix)
        counts['prefill_tokens']+=len(ids)
        return forward(tensor([ids])).past_key_values
    rows=[]
    notes=[]
    checks=[]
    cases=json.loads(Path('fixtures.json').read_text())['cases']
    with torch.inference_mode():
        for c in cases:
            for ri,r in enumerate(c['renderings']):
                register_query='>>> print('+', '.join(r['names'])+')\n'
                for vi,lines in enumerate(r['programs']):
                    source=DEMO+''.join('>>> '+line+'\n' for line in lines)
                    baseline=prefill(source)
                    note_state=fork(baseline,1)
                    ids=enc(register_query)
                    counts['note_decode_tokens']+=len(ids)
                    pred=forward(tensor([ids]),note_state)
                    generated=[]
                    for step in range(12):
                        picked=pred.logits[0,-1,:].argmax().item()
                        generated.append(picked)
                        text=tok.decode(generated)
                        if '\n' in text or picked==tok.eos_token_id or step+1==12:
                            break
                        counts['note_decode_tokens']+=1
                        pred=forward(tensor([[picked]]),note_state)
                    note=text.split('\n',1)[0]
                    oracle=' '.join(map(str,c['states'][vi]))
                    notes.append(dict(case=c['id'],render=ri,version=vi,text=note,
                                      tokens=generated,oracle=oracle))
                    # Actual model line is passed verbatim. No parse or correction enters inference.
                    prefixes={
                        'source':source,
                        'note':DEMO+register_query+note+'\n',
                        'both':source+register_query+note+'\n',
                        'oracle':DEMO+register_query+oracle+'\n'}
                    for arm,prefix in prefixes.items():
                        cache=baseline if arm=='source' else prefill(prefix)
                        suffixes=[]
                        for v,name in enumerate(r['names']):
                            for add in [0,1]:
                                question='>>> print('+name+(' + 1' if add else '')+')\n'
                                suffixes.append((v,add,question,enc(question)))
                        for length in sorted({len(x[3]) for x in suffixes}):
                            batch=[x for x in suffixes if len(x[3])==length]
                            counts['queried_tokens']+=length*len(batch)
                            logits=forward(tensor([x[3] for x in batch]),fork(cache,len(batch))).logits[:,-1,:].float()
                            for ii,(v,add,question,ids) in enumerate(batch):
                                label=c['states'][vi][v]+add
                                scores=logits[ii,digit_ids].tolist()
                                top=logits[ii].argmax().item()
                                rows.append(dict(case=c['id'],render=ri,version=vi,arm=arm,var=v,add=add,
                                    changed=v in c['changed'],label=label,top_id=top,top=tok.decode([top]),
                                    correct=top==digit_ids[label],scores=scores,
                                    canonical=enc(prefix+question)==enc(prefix)+ids))
                                if c['id']==0 and ri==0 and vi==0 and ii==0:
                                    full=forward(tensor([enc(prefix)+ids]),cache_output=False).logits[0,-1,:].float()
                                    checks.append(dict(arm=arm,add=add,top_match=top==full.argmax().item(),
                                          digit_max_error=(full[digit_ids]-logits[ii,digit_ids]).abs().max().item(),
                                          monolithic_top=tok.decode([full.argmax().item()])))
            print('finished family',c['id'],flush=True)
    # Python lists and cache forks are included in the inference wall clock. No throughput claim.
    out=dict(model='ByteDance/Ouro-1.4B',revision='574fa66cb8bf5abdc979642d01cf2b79b16bfab1',
        gpu=torch.cuda.get_device_name(),torch=torch.__version__,transformers=transformers.__version__,
        node=platform.node(),job=os.environ['SLURM_JOB_ID'],wall_seconds=time.monotonic()-start,
        fixture_sha256=hashlib.sha256(Path('fixtures.json').read_bytes()).hexdigest(),
        checks=checks,counts=counts,notes=notes,rows=rows)
    with gzip.GzipFile('raw.json.gz','wb',mtime=0) as f:
        f.write(json.dumps(out,separators=(',',':')).encode())

if __name__=='__main__':
    main()
