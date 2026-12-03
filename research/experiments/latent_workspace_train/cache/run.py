"""Verify and measure physically compact shared-workspace caches for trained Ouro."""
from collections import defaultdict
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import sys
import time

import torch
import transformers
from transformers import AutoModelForCausalLM,AutoTokenizer

from engine import cache_bytes, consume, monolithic, prefill, without_source

HERE=Path(__file__).resolve().parent
TRAIN=HERE.parent
sys.path.insert(0,str(TRAIN))
from data import prompt

AUDIT_IDS={0,6,16,21}
MODEL=Path('/scratch/memoozd/rrl/latent-app-ouro-20261203/ouro')
ARMS=('ordinary','ordinary_no_slots','sealed_full','sealed_compact')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def program(tokenizer, case, version):
    encode=lambda t: tokenizer.encode(t,add_special_tokens=False)
    qs=[]
    for name in range(3):
        for offset in range(3):
            demo,src,slot,q=prompt(case,version,name,offset)
            prefix_ids=encode(demo+src+slot)
            question=encode(q)
            no_slots=encode(demo+src)
            assert encode(demo+src+slot+q)==prefix_ids+question
            assert encode(demo+src+q)==no_slots+question
            gold=case['states'][version][name]+offset
            ids=encode(str(gold))
            assert len(ids)==1 and encode(demo+src+slot+q+str(gold))==prefix_ids+question+ids
            qs.append(dict(name=name,offset=offset,question=question,gold=gold,gold_id=ids[0]))
    demo_len=len(encode(demo))
    sep=len(no_slots)
    assert prefix_ids[:demo_len]==encode(demo) and prefix_ids[:sep]==no_slots
    return prefix_ids,demo_len,sep,qs


def measure(call):
    torch.cuda.synchronize()
    t=time.monotonic()
    out=call()
    torch.cuda.synchronize()
    return out,1e3*(time.monotonic()-t)


def logits_data(logits,questions,digit_ids):
    result=[]
    values,top_indices=logits.float().topk(2)
    digit_logits=logits[:,digit_ids].float().tolist()
    for i, q in enumerate(questions):
        gold_id=q['gold_id']
        result.append(dict(top=top_indices[i,0].item(),gold=gold_id,
                           rank=(logits[i]>logits[i,gold_id]).sum().item()+1,
                           top_margin=(values[i,0]-values[i,1]).item(),digits=digit_logits[i]))
    return result


def compare(a,b):
    diff=(a.float()-b.float()).abs()
    return [dict(same_top=bool(c),max_delta=float(mx),mean_delta=float(mean))
            for c,mx,mean in zip(a.argmax(-1)==b.argmax(-1),diff.amax(-1),diff.mean(-1))]


def benchmark(model,prefix_ids,demo,sep,qs,arm):
    """Single client, sequential independent queries; include fork work and compact allocation."""
    seq=prefix_ids[:sep] if arm=='ordinary_no_slots' else prefix_ids
    mono=arm.startswith('mono_')
    seal=arm in ('sealed_full','mono_sealed')
    pre_time=copy_time=0.
    logical0=physical0=0
    torch.cuda.synchronize()
    before=torch.cuda.memory_allocated()
    torch.cuda.reset_peak_memory_stats()
    if not mono:
        context,pre_time=measure(lambda:prefill(model,seq,demo,sep))
        if arm=='sealed_compact':
            compact,copy_time=measure(lambda:without_source(context))
            del context
            context=compact
        stored=cache_bytes(context.kv)
        logical0,physical0=stored['logical'],stored['physical']
        kept=len(context.logical)
    else:
        kept=0
    timings=[]
    outputs=[]
    token_layers=0 if mono else len(seq)*96
    score_positions=0 if mono else len(seq)**2*96
    for q in qs:
        ids=q['question']
        if mono:
            out,elapsed=measure(lambda:monolithic(model,seq,demo,sep,[ids],seal))
            length=len(seq)+len(ids)
            token_layers+=length*96
            score_positions+=length**2*96
        else:
            out,elapsed=measure(lambda:consume(model,context,[ids],seal))
            token_layers+=len(ids)*96
            score_positions+=len(ids)*(kept+len(ids))*96
        outputs.append(out.argmax().item())
        timings.append(elapsed)
    return dict(prefill_ms=pre_time,compact_ms=copy_time,per_query_ms=timings,
                total_ms=pre_time+copy_time+sum(timings),stored_kv_bytes=physical0,
                logical_kv_bytes=logical0,peak_increment_bytes=torch.cuda.max_memory_allocated()-before,
                prefix_tokens=len(seq),kept_tokens=kept,executed_token_layers=token_layers,
                dense_query_key_positions_per_head=score_positions,answers=outputs)


def run_arm(model,tok,cases,name):
    digit_ids=[tok.encode(str(i),add_special_tokens=False)[0] for i in range(10)]
    all_rows=[]
    checks=[]
    timings=[]
    inventory=[]
    for case in cases:
        for ver in range(2):
            prefix,demo,sep,qs=program(tok,case,ver)
            grouped=defaultdict(list)
            for q in qs:
                grouped[len(q['question'])].append(q)
            intact=prefill(model,prefix,demo,sep)
            compact=without_source(intact)
            plain=prefill(model,prefix[:sep],demo,sep)
            b0,b1,b2=map(cache_bytes,(intact.kv,compact.kv,plain.kv))
            for b,c in ((b0,intact),(b1,compact),(b2,plain)):
                assert b['physical']==b['logical'] and b['logical']==len(c.logical)*2*96*model.config.hidden_size*2
            assert not (set(k.untyped_storage().data_ptr() for k in compact.kv.key_cache)&
                        set(k.untyped_storage().data_ptr() for k in intact.kv.key_cache))
            inventory.append(dict(id=case['id'],ver=ver,demo=demo,sep=sep,full=len(prefix),
                             full_bytes=b0['physical'],compact_bytes=b1['physical'],plain_bytes=b2['physical'],
                             slots_only_bytes=(len(prefix)-sep)*b0['physical']//len(prefix),
                             program_utf8_bytes=len(prompt(case,ver,0,0)[1].encode()),
                             source_token_id_bytes_int32=(sep-demo)*4))
            for group in grouped.values():
                suffixes=[x['question'] for x in group]
                outputs={'ordinary':consume(model,intact,suffixes,False),
                         'ordinary_no_slots':consume(model,plain,suffixes,False),
                         'sealed_full':consume(model,intact,suffixes,True),
                         'sealed_compact':consume(model,compact,suffixes,False)}
                comparisons={'compact_vs_masked':compare(outputs['sealed_compact'],outputs['sealed_full'])}
                if case['id'] in AUDIT_IDS:
                    for arm,seq,seal in [('ordinary',prefix,False),('ordinary_no_slots',prefix[:sep],False),
                                         ('sealed_full',prefix,True),('sealed_compact',prefix,True)]:
                        ref=monolithic(model,seq,demo,sep,suffixes,seal)
                        comparisons[arm+'_vs_monolithic']=compare(outputs[arm],ref)
                scores={k:logits_data(v,group,digit_ids) for k,v in outputs.items()}
                for j,q in enumerate(group):
                    keys=dict(id=case['id'],ver=ver,name=q['name'],offset=q['offset'])
                    all_rows.append(dict(**keys,changed=q['name'] in case['changed'],scores={k:v[j] for k,v in scores.items()}))
                    checks.append(dict(**keys,checks={k:v[j] for k,v in comparisons.items()}))
            del intact,compact,plain
            if case['id'] in AUDIT_IDS and ver==0:
                order=list(ARMS)+['mono_ordinary','mono_sealed']
                random.Random(3407+case['id']).shuffle(order)
                for arm in order:
                    timing=benchmark(model,prefix,demo,sep,qs,arm)
                    timings.append(dict(id=case['id'],arm=arm,**timing))
    return dict(adapter=name,rows=all_rows,checks=checks,timings=timings,caches=inventory)


def main():
    started=time.monotonic()
    torch.manual_seed(3407)
    tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(MODEL,local_files_only=True,trust_remote_code=True,
            torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    assert model.model.total_ut_steps==4 and model.config.num_hidden_layers==24
    test=TRAIN/'test.json'
    cases=json.loads(test.read_text())
    inventory={}
    dst=HERE/'raw.json.gz'
    metadata=dict(job=os.environ.get('SLURM_JOB_ID'),device=torch.cuda.get_device_name(),host=platform.node(),
                   torch=torch.__version__,transformers=transformers.__version__,dataset_sha256=sha(test))
    outputs=[]
    from train import install
    adapters=None
    for name in ('base','full','sealed'):
        if name!='base':
            if adapters is None:
                adapters=install(model)
            ck=TRAIN/f'{name}-192.pt'
            load=torch.load(ck,map_location='cpu',weights_only=True)
            assert set(load['adapters'])==set(adapters)
            with torch.no_grad():
                for k,dest in adapters.items():
                    dest.copy_(load['adapters'][k].to(device=dest.device,dtype=dest.dtype))
            inventory[name]=sha(ck)
        with torch.inference_mode():
            results=run_arm(model,tok,cases,name)
        outputs.append(results)
        metadata['elapsed_seconds']=time.monotonic()-started
        with gzip.open(dst,'wt') as f:
            json.dump(dict(metadata=metadata,checkpoints=inventory,outputs=outputs),f,separators=(',',':'))
        print(name,len(results['rows']),metadata['elapsed_seconds'],flush=True)


if __name__=='__main__':
    main()
