"""Track and exchange native loop-boundary states on counterfactual REPL programs."""
import argparse
import hashlib
import json
import os
import platform
import sys
import time
from pathlib import Path

import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer


def make_pairs():
    demonstrations = ">>> a = 2\n>>> b = a\n>>> print(b + 2)\n4\n>>> b = 3\n>>> a = b\n>>> a = 5\n>>> print(a + 1)\n6\n"
    pairs = []
    for source, dest in [('x', 'y'), ('y', 'x')]:
        for add in (1, 2):
            for left, right in [(1, 4), (5, 2), (2, 6), (4, 1), (3, 5), (6, 3)]:
                fixed = next(x for x in (4, 3, 2, 5) if x not in (left, right))
                for live in (True, False):
                    target = dest if live else str(fixed)
                    cases = []
                    for x in (left, right):
                        program = [f"{source} = {x}", f"{dest} = {source}",
                                   f"{dest} = {target}", f"print({dest} + {add})"]
                        prompt = demonstrations + "".join(f">>> {line}\n" for line in program)
                        # All program statements are constructed from literals in these loops.
                        env = {}
                        for statement in program[:3]:
                            var, rhs = statement.split(" = ")
                            env[var] = int(rhs) if rhs.isdigit() else env[rhs]
                        expect = env[dest] + add
                        assert expect == ((x if live else fixed) + add)
                        cases.append(dict(prompt=prompt, expected=expect, live_answer=x+add))
                    pairs.append(dict(register=source, addition=add, digits=[left,right], live=live, cases=cases))
    return pairs


def readout(model, tokenizer, digits, state, cases):
    logits = model.lm_head(state[:, -1, :]).float()
    rows = []
    for i, row in enumerate(logits):
        top = int(row.argmax())
        correct = digits[cases[i]['expected']]
        rows.append(dict(top_id=top, top_token=tokenizer.decode([top]), correct_id=correct,
                         whole_rank=int((row > row[correct]).sum())+1,
                         digit_logits=row[digits].tolist(), top_logit=float(row[top])))
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', required=True)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    started = time.monotonic()
    torch.manual_seed(3407)
    path = Path(args.model).resolve()
    tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(path, trust_remote_code=True, local_files_only=True,
              torch_dtype=torch.bfloat16, attn_implementation="eager").cuda().eval()
    assert model.model.total_ut_steps == 4
    digits = []
    for i in range(10):
        ids = tokenizer.encode(str(i), add_special_tokens=False)
        assert len(ids) == 1
        digits.append(ids[0])
    pairs = make_pairs()
    metadata = dict(device=torch.cuda.get_device_name(), torch=torch.__version__,
               transformers=transformers.__version__, python=sys.version, torch_seed=3407,
               host=platform.node(), slurm=os.environ.get('SLURM_JOB_ID'),
               prompts_sha256=hashlib.sha256(json.dumps(pairs, sort_keys=True).encode()).hexdigest())
    results = []
    with torch.inference_mode():
        for index, pair in enumerate(pairs):
            cases = pair['cases']
            ids = tokenizer([c['prompt'] for c in cases], return_tensors='pt', add_special_tokens=False)['input_ids'].cuda()
            for i,case in enumerate(cases):
                full = tokenizer.encode(case['prompt']+str(case['expected']), add_special_tokens=False)
                assert full == ids[i].tolist()+[digits[case['expected']]]
            differences = (ids[0] != ids[1]).nonzero().reshape(-1).tolist()
            assert len(differences) == 1
            changed = differences[0]
            pure_output, states, gates = model.model(input_ids=ids, use_cache=False)
            raw = [readout(model,tokenizer,digits,h,cases) for h in states]
            native = model(input_ids=ids, use_cache=False, logits_to_keep=1).logits[:, -1, :].float()
            last = model.lm_head(states[-1][:,-1,:]).float()
            default_delta = (native - last).abs().max().item()
            default_top = native.argmax(dim=-1).tolist()
            if index == 0:
                forced = model(input_ids=ids, use_cache=False, logits_to_keep=1, exit_at_step=3).logits[:, -1, :].float()
                metadata['forced_fourth_max_abs_delta'] = (forced-last).abs().max().item()
                assert metadata['forced_fourth_max_abs_delta'] < 0.1
            native_state = states[1].clone()
            assert torch.equal(native_state[0,:changed],native_state[1,:changed])
            paths={}
            for arm in ['identity','all','edit_only','suffix','last_only','norm']:
                ticks = []
                def exchange(module, inputs, output):
                    ticks.append(1)
                    if len(ticks)!=2:
                        return output
                    if arm=='identity':
                        return output
                    donor=output.flip(0)
                    if arm=='all':
                        return donor
                    if arm=='norm':
                        factor = donor.float().norm(dim=-1,keepdim=True) / output.float().norm(dim=-1,keepdim=True).clamp_min(1e-12)
                        return (output.float()*factor).to(output.dtype)
                    result=output.clone()
                    indexer={'edit_only':changed,'suffix':slice(changed+1,None),'last_only':-1}[arm]
                    result[:,indexer] = donor[:,indexer]
                    return result
                handle = model.model.norm.register_forward_hook(exchange)
                try:
                    _, patched, _ = model.model(input_ids=ids, use_cache=False)
                finally:
                    handle.remove()
                assert len(ticks)==4
                if arm in ('identity','all'):
                    expected=states[-1] if arm=='identity' else states[-1].flip(0)
                    assert torch.equal(expected,patched[-1]), (index,arm)
                paths[arm] = readout(model,tokenizer,digits,patched[-1],cases)
            result=dict(index=index,pair=pair,changed_token=changed,tokens=ids.tolist(),default_top=default_top,default_delta=default_delta,passes=raw,arms=paths)
            results.append(result)
            if index%8==0:
                print(index,raw[-1][0]['top_token'],raw[-1][1]['top_token'],flush=True)
    metadata['wall_s']=time.monotonic()-started
    metadata['peak_cuda_bytes']=torch.cuda.max_memory_allocated()
    Path(args.out).write_text(json.dumps(dict(metadata=metadata,results=results),separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
