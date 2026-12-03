"""Frozen Ouro prefix-reuse baselines, once per source and once per pre-query note."""
from collections import defaultdict
from pathlib import Path
import argparse
import gzip
import hashlib
import json
import os
import platform
import time

import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer

from panel import CASES_PATH, DEMO, MARKER, load_panel

def timed(call):
    torch.cuda.synchronize()
    start = time.perf_counter_ns()
    result = call()
    torch.cuda.synchronize()
    return result, (time.perf_counter_ns() - start) / 1e6

def byte_size(cache):
    return sum(t.numel()*t.element_size() for layer in (cache.key_cache,cache.value_cache)
               for t in layer if t is not None)

def branch(cache):
    other=type(cache)(cache.max_cache_size)
    other._seen_tokens=cache._seen_tokens
    other.key_cache=cache.key_cache.copy()
    other.value_cache=cache.value_cache.copy()
    return other

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('model', type=Path)
    args=parser.parse_args()
    start=time.monotonic()
    tok=AutoTokenizer.from_pretrained(args.model,local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(args.model,trust_remote_code=True,local_files_only=True,
                    torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    torch.manual_seed(172046)
    enc=lambda s: tok.encode(s,add_special_tokens=False)
    digits=[enc(str(i)) for i in range(10)]
    assert all(len(x)==1 for x in digits)
    digits=[x[0] for x in digits]
    units=model.config.num_hidden_layers*model.config.total_ut_steps

    def forward(ids,cache=None,cache_output=True):
        t=torch.tensor([ids],device='cuda')
        kwargs={}
        if cache is not None:
            past=cache.get_seq_length()
            row=torch.arange(past,past+len(ids),device=t.device)
            col=torch.arange(past+len(ids),device=t.device)
            mask=torch.zeros((len(ids),past+len(ids)),device=t.device,dtype=model.dtype)
            mask.masked_fill_(col[None,:]>row[:,None],torch.finfo(model.dtype).min)
            kwargs['attention_mask']={'full_attention':mask[None,None]}
        return model(input_ids=t,use_cache=cache_output,past_key_values=cache,logits_to_keep=1,**kwargs)

    def prep(prefix):
        ids=enc(prefix)
        result,ms=timed(lambda:forward(ids))
        return result.past_key_values,dict(tokens=len(ids),ms=ms,bytes=byte_size(result.past_key_values))

    def note(cache,prompt):
        def write():
            c=branch(cache)
            initial_ids=enc(prompt)
            prediction=forward(initial_ids,c)
            generated=[]
            for step in range(12):
                digit=prediction.logits[0,-1].argmax().item()
                generated.append(digit)
                text=tok.decode(generated)
                if '\n' in text or digit==tok.eos_token_id or step+1==12:
                    break
                prediction=forward([digit],c)
            return dict(text=text.split('\n',1)[0],output_ids=generated,
                        processed_tokens=len(initial_ids)+len(generated)-1,
                        end_kv_bytes=byte_size(c))
        info,ms=timed(write)
        info['ms']=ms
        return info

    answers=[]
    costs=[]
    all_notes=[]
    replay=[]
    worlds=load_panel()
    with torch.inference_mode():
        warm,_=prep(DEMO)
        for k in range(5):
            forward(enc('>>> print(1)\n'),branch(warm))
        del warm
        for ix,world in enumerate(worlds):
            meta={key:world[key] for key in ['case','render','version']}
            nq='>>> print('+', '.join(world['names'])+')\n'
            # Source ends in a marker only for the precise native answer template.
            bare_source=DEMO+world['program']
            src,src_cost=prep(bare_source)
            authored=note(src,nq)
            exact=' '.join(map(str,world['state']))
            all_notes.append(dict(**meta,note_prompt=nq,oracle=exact,**authored))
            cache_data={}
            for arm in ['source','note','oracle']:
                if arm=='source':
                    if MARKER:
                        out,ms=timed(lambda:forward(enc(MARKER),branch(src)))
                        cache=out.past_key_values
                        cost={'tokens':src_cost['tokens']+len(enc(MARKER)),'ms':src_cost['ms']+ms,'bytes':byte_size(cache)}
                        del out
                    else:
                        cache,cost=src,src_cost.copy()
                    prefix=bare_source+MARKER
                else:
                    line=authored['text'] if arm=='note' else exact
                    prefix=DEMO+nq+line+'\n'+MARKER
                    cache,cost=prep(prefix)
                cache_data[arm]=(cache,prefix,cost)

            # Deterministic rotation is shared by arms and the two worlds.
            native=[q for q in world['queries'] if q['add'] in (0,1)]
            offset=(world['case']+world['render'])%len(native)
            queries=native[offset:]+native[:offset]+[q for q in world['queries'] if q['add']==2]
            response_times=defaultdict(list)
            response_tokens=defaultdict(list)
            for qi,q in enumerate(queries):
                query=q['question']
                ids=enc(query)
                arm_names=['source','note','oracle']
                # Rotate execution order to distribute thermal and first-call effects.
                order=(ix+qi)%3
                for arm in arm_names[order:]+arm_names[:order]:
                    cache,prefix,_=cache_data[arm]
                    expected=q['answer']
                    assert 0<=expected<=9
                    assert enc(prefix+query)==enc(prefix)+ids
                    assert enc(prefix+query+str(expected))==enc(prefix)+ids+[digits[expected]]
                    def answer():
                        result=forward(ids,branch(cache))
                        v=result.logits[0,-1].float()
                        return v.argmax().item(),v[digits].tolist()
                    (top,scores),ms=timed(answer)
                    answers.append(dict(**meta,arm=arm,var=q['var'],add=q['add'],changed=q['changed'],
                                        label=expected,query=query,top_id=top,top=tok.decode([top]),
                                        correct=top==digits[expected],digit_logits=scores,ms=ms,
                                        prefix_tokens=cache.get_seq_length(),suffix_tokens=len(ids)))
                    response_times[arm].append(ms)
                    response_tokens[arm].append(len(ids))
                    if ix==0:
                        full=forward(enc(prefix+query),cache_output=False).logits[0,-1].float()
                        replay.append(dict(arm=arm,question=query,top_match=top==full.argmax().item(),
                                      digit_max_delta=max(abs(a-b) for a,b in zip(full[digits].tolist(),scores))))
            for arm,(cache,_,cost) in cache_data.items():
                pre_ms=cost['ms']
                pre_tokens=cost['tokens']
                if arm=='note':
                    pre_ms+=src_cost['ms']+authored['ms']
                    pre_tokens+=src_cost['tokens']+authored['processed_tokens']
                budgets={}
                for n in (1,2,4,6):
                    t=pre_tokens+sum(response_tokens[arm][:n])
                    budgets[n]=dict(ms=pre_ms+sum(response_times[arm][:n]),tokens=t,block_tokens=t*units)
                costs.append(dict(**meta,arm=arm,source=src_cost,cache=cost,
                                 total_preparation_ms=pre_ms,total_preparation_tokens=pre_tokens,budgets=budgets))
            if ix%16==0:print('world',ix,'/',len(worlds),flush=True)
    data=dict(model='ByteDance/Ouro-1.4B',revision='574fa66cb8bf5abdc979642d01cf2b79b16bfab1',
              demo=DEMO,marker=MARKER,torch=torch.__version__,transformers=transformers.__version__,
              gpu=torch.cuda.get_device_name(),node=platform.node(),job=os.environ.get('SLURM_JOB_ID'),
              seconds=time.monotonic()-start,weights_layers=model.config.num_hidden_layers,
              recurrent_passes=model.config.total_ut_steps,
              fixture_sha256=hashlib.sha256(Path(CASES_PATH).read_bytes()).hexdigest(),
              replay=replay,rows=answers,costs=costs,notes=all_notes)
    with gzip.GzipFile('raw.json.gz','wb',mtime=0) as f:
        f.write(json.dumps(data,separators=(',',':')).encode())
    print('finished',len(worlds),'worlds',len(answers),'decisions',flush=True)

if __name__=='__main__':
    main()
