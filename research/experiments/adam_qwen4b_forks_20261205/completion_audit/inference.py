"""Run from the parent job's scratch directory. No optimizer allocation or updates."""
import json
import os
import sys
from pathlib import Path

import numpy as np
import torch

AUDIT = Path(__file__).resolve().parent
sys.path.insert(0, str(AUDIT.parent))
import run as parent
from preserve import load_weights


class Frozen:
    on = parent.Learner.on
    sample = parent.Learner.sample

    def __init__(self, device):
        self.d = device
        self.on()
        self.model = parent.AutoModelForCausalLM.from_pretrained(
            "model", dtype=torch.bfloat16, device_map={"": device},
            attn_implementation="sdpa", local_files_only=True).eval()

    @torch.no_grad()
    def restore(self, arrays):
        assert set(dict(self.model.named_parameters())) == set(arrays)
        for name, p in self.model.named_parameters():
            assert tuple(p.shape) == arrays[name].shape
            p.copy_(torch.from_numpy(arrays[name]))


def weights(a, b, source):
    sums = np.zeros(4, dtype=np.float64)
    changed = total = 0
    assert a.keys() == b.keys() == source.keys()
    for k in a:
        shape = a[k].shape
        assert shape == b[k].shape == source[k].shape
        for i in range(0,a[k].size,1048576):
            sl = slice(i,i+1048576)
            x,y,z = (v[k].reshape(-1)[sl] for v in (a,b,source))
            for j,d in enumerate((x-y,x-z,y-z,z)):
                sums[j] += np.sum(np.square(d,dtype=np.float64))
            changed += int((torch.from_numpy(x).bfloat16()!=torch.from_numpy(y).bfloat16()).sum())
            total += len(x)
    l2, da, db, norm = np.sqrt(sums).tolist()
    return dict(l2=l2, relative_to_source_norm=l2/norm, carry_from_source=da,
                matched_from_source=db, bf16_different=changed, elements=total)


@torch.inference_mode()
def logits(net):
    vectors=[]
    for i in parent.banks[0][:32]:
        row=parent.rows[i]
        prompt=parent.TOKEN.apply_chat_template([{"role":"user","content":row["question"]+
             "\nShow a short calculation. End with #### followed by the integer answer."}],
             tokenize=False,add_generation_prompt=True,enable_thinking=False)
        ids=parent.TOKEN.encode(prompt,add_special_tokens=False)
        rationale=parent.TOKEN.encode(row["answer"].split("####")[0],add_special_tokens=False)
        for suffix in ([],rationale[:len(rationale)//2]):
            v=net.model(torch.tensor([ids+suffix],device=net.d),use_cache=False,
                        logits_to_keep=1).logits[0,-1].float().cpu()
            vectors.append(v)
    return torch.stack(vectors)


def main():
    idx=int(sys.argv[1])
    fork=parent.CFG["forks"][idx]
    net=Frozen(idx)
    folder=Path("weights")/f"fork-{fork}"
    source=load_weights(folder/"source")
    result={}
    for stage in ("immediate","evaluated"):
        a,b=(load_weights(folder/x/stage) for x in ("carry","matched"))
        result[stage]=weights(a,b,source)
        net.restore(a)
        x=logits(net)
        net.restore(b)
        y=logits(net)
        lx=x.log_softmax(-1)
        ly=y.log_softmax(-1)
        result[stage].update(logit_rms=(x-y).square().mean().sqrt().item(),
             symmetric_kl=((lx.exp()-ly.exp())*(lx-ly)).sum(-1).mean().item()/2,
             argmax_flips=int((x.argmax(-1)!=y.argmax(-1)).sum()),prefixes=len(x))
    imm=result["immediate"]["l2"]
    result["l2_ratio"]=result["evaluated"]["l2"]/imm if imm else None
    (AUDIT/f"divergence-{fork}.json").write_text(json.dumps(result,indent=2))
    ids=parent.banks[0]+parent.banks[1]
    # Separate seed ranges also avoid streams used in the parent job.
    for arm,arrays in enumerate((a,b)):
        net.restore(arrays)
        path=AUDIT/f"samples-{fork}-{arm}.jsonl"
        tmp=path.with_suffix(".partial")
        with tmp.open("w") as f:
            for draw in range(8):
                for k in range(0,len(ids),16):
                    seed=12000000+idx*100000+arm*10000+draw*1000+k
                    for i,_,tokens,text,ok in net.sample(ids[k:k+16],1,seed):
                        f.write(json.dumps(dict(id=i,draw=draw,seed=seed,correct=ok,
                                   tokens=len(tokens),text=text))+"\n")
        os.replace(tmp,path)


if __name__=="__main__":
    torch.set_num_threads(2)
    main()
