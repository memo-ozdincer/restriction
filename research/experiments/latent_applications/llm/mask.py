"""Late causal attention masks for the causal source-swap experiment."""
import json
import os
import platform
import time
from pathlib import Path

import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer

from probe import make_pairs, readout


def apply_mask(model, ids, position, changed, swap, read_position):
    """Mask the specified key for all later queries only after two complete passes."""
    stats = dict(seen=0, targeted=0)
    observed_weights = []
    norm_calls = []

    def restrict(module,args,kwargs):
        stats['seen'] += 1
        if position is None or kwargs['current_ut'] < 2:
            return None
        mask = kwargs['attention_mask']
        assert mask is not None and mask.ndim == 4 and mask.is_floating_point()
        assert mask.shape[-2:] == (ids.shape[-1], ids.shape[-1])
        if stats['targeted']==0:
            assert torch.all(mask[...,position,position]==0)
            assert torch.all(mask[...,position+1:,position]==0)
            assert torch.all(mask[...,position,position+1:]<0)
        updated = mask.clone()
        updated[...,position+1:,position] = torch.finfo(mask.dtype).min
        stats['targeted'] += 1
        return args,dict(kwargs,attention_mask=updated)

    def observe(module,args,kwargs,output):
        if kwargs['current_ut'] >= 2:
            attention = output[1]
            assert attention.shape[:2] == (2,model.config.num_attention_heads)
            observed_weights.append(attention[...,read_position+1:,read_position].amax())

    def swap_state(module,args,out):
        norm_calls.append(1)
        if len(norm_calls)==2 and swap:
            result=out.clone()
            result[:,changed] = out.flip(0)[:,changed]
            return result
        return out

    handles=[]
    for layer in model.model.layers:
        handles.append(layer.self_attn.register_forward_pre_hook(restrict,with_kwargs=True))
        handles.append(layer.self_attn.register_forward_hook(observe,with_kwargs=True))
    handles.append(model.model.norm.register_forward_hook(swap_state))
    try:
        _,states,_=model.model(input_ids=ids,use_cache=False)
    finally:
        for h in handles:
            h.remove()
    assert len(norm_calls)==4 and stats['seen']==96 and len(observed_weights)==48
    assert stats['targeted']==(48 if position is not None else 0)
    stats['observed_peak']=torch.stack(observed_weights).max().item()
    if position is not None:
        assert position==read_position and stats['observed_peak']==0.
    return states,stats


def main():
    started=time.monotonic()
    path=Path('ouro').resolve()
    torch.manual_seed(3407)
    tokenizer=AutoTokenizer.from_pretrained(path,local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(path,local_files_only=True,trust_remote_code=True,
            torch_dtype=torch.bfloat16,attn_implementation='eager').cuda().eval()
    assert model.model.total_ut_steps==4
    digit_ids=[tokenizer.encode(str(x),add_special_tokens=False)[0] for x in range(10)]
    raw=json.loads(Path('output.json').read_text())
    results=[]
    with torch.inference_mode():
        for index,pair in enumerate(make_pairs()):
            original=raw['results'][index]
            assert original['pair']==pair
            ids=torch.tensor(original['tokens'],device='cuda')
            source=original['changed_token']
            # Locate '5' in '>>> a = 5\n' of the demonstration.
            prefix=pair['cases'][0]['prompt'].split('>>> a = 5\n')[0]+'>>> a = '
            control=len(tokenizer.encode(prefix,add_special_tokens=False))
            assert control<source and list(ids[:,control].tolist())==[digit_ids[5]]*2
            output={}
            for mask_name,pos in [('native',None),('source',source),('control',control)]:
                for swap in (False,True):
                    states,stats=apply_mask(model,ids,pos,source,swap, pos if pos is not None else source)
                    if mask_name=='native' and not swap:
                        native_first=states[0].clone()
                        native_second=states[1].clone()
                    assert torch.equal(states[0],native_first)
                    if swap:
                        check=native_second.clone()
                        check[:,source]=native_second.flip(0)[:,source]
                    else:
                        check=native_second
                    assert torch.equal(states[1],check)
                    last=states[-1]
                    if mask_name=='source' and not swap:
                        source_masked=last[:,-1,:].clone()
                    if mask_name=='source' and swap:
                        assert torch.equal(source_masked,last[:,-1,:])
                    scored=readout(model,tokenizer,digit_ids,last,pair['cases'])
                    if mask_name=='native':
                        assert scored==original['arms']['edit_only' if swap else 'identity']
                    output[f"{mask_name}_{int(swap)}"]=dict(scores=scored,stats=stats)
            results.append(dict(index=index,source=source,control=control,arms=output))
    doc=dict(results=results,slurm=os.environ.get('SLURM_JOB_ID'),host=platform.node(),
             device=torch.cuda.get_device_name(),seconds=time.monotonic()-started,
             torch=torch.__version__,transformers=transformers.__version__)
    Path('masked.json').write_text(json.dumps(doc,separators=(',',':'))+'\n')

if __name__=='__main__':
    main()
