import concurrent.futures
import hashlib
import json
import os
import platform
import re
import time
from pathlib import Path

import numpy as np
import torch
import transformers
from preserve import paired, save_weights
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path.cwd()
CFG = dict(seed=251205, lr=1e-6, b1=.9, b2=.999, eps=1e-8, lengths=192,
           group=4, prompts=8, eval_batch=16, panel=128, forks=[8,16,24,32], horizon=3)
TOKEN = AutoTokenizer.from_pretrained("model", local_files_only=True, padding_side="left")
TOKEN.pad_token = TOKEN.eos_token
rows = [json.loads(line) for line in Path("train.jsonl").read_text().splitlines()]
perm = np.random.default_rng(CFG["seed"]).permutation(len(rows)).tolist()
banks = [perm[:128], perm[128:256]]
training = perm[256:]
assert len(set(x["question"] for x in rows)) == len(rows) or not (
    {rows[i]["question"] for i in perm[:256]} & {rows[i]["question"] for i in training})
answer_re = re.compile(r"####\s*([+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.0+)?)\s*[.!]?\s*$")

def parse(s):
    m = answer_re.search(s)
    return int(m[1].replace(",","").split(".")[0]) if m else None

labels = [parse(x["answer"]) for x in rows]
assert all(x is not None for x in labels)
start = time.monotonic()
def record(name, data):
    with open(name, "a") as f:
        f.write(json.dumps(data)+"\n")

def digest(x):
    return hashlib.sha256(x.detach().contiguous().view(torch.uint8).cpu().numpy().tobytes()).hexdigest()

class Learner:
    def __init__(self, device):
        self.d = device
        self.on()
        self.model = AutoModelForCausalLM.from_pretrained("model", dtype=torch.bfloat16,
            device_map={"":device}, attn_implementation="sdpa", local_files_only=True)
        self.model.eval()  # disable dropout for on-policy replay; gradients stay enabled
        self.ps = list(self.model.parameters())
        self.master = [p.detach().float() for p in self.ps]
        self.m = [torch.zeros_like(p) for p in self.master]
        self.v = [torch.zeros_like(p) for p in self.master]
        self.t = 0

    def on(self):
        torch.cuda.set_device(self.d)

    @torch.no_grad()
    def copy_from(self, src):
        self.on()
        self.t = src.t
        for dsts, sources in zip((self.ps,self.master,self.m,self.v),
                                 (src.ps,src.master,src.m,src.v)):
            for dst,s in zip(dsts,sources):
                dst.copy_(s)
        for p,s in zip(self.ps,src.ps):
            p.grad = s.grad.to(self.d,copy=True)

    @torch.no_grad()
    def sample(self, ids, n, seed):
        self.on()
        torch.cuda.default_generators[self.d].manual_seed(seed)
        texts = [TOKEN.apply_chat_template([{"role":"user","content":rows[i]["question"]+
                    "\nShow a short calculation. End with #### followed by the integer answer."}],
                    tokenize=False,add_generation_prompt=True,enable_thinking=False)
                 for i in ids]
        # use explicit padding to keep the shared tokenizer thread-safe
        seq = [TOKEN.encode(s,add_special_tokens=False) for s in texts]
        width = max(map(len,seq))
        inp = torch.tensor([[TOKEN.pad_token_id]*(width-len(s))+s for s in seq],device=self.d)
        mask = torch.tensor([[0]*(width-len(s))+[1]*len(s) for s in seq],device=self.d)
        out = self.model.generate(input_ids=inp,attention_mask=mask,do_sample=True,temperature=.8,
                  top_p=1.,top_k=0,max_new_tokens=CFG["lengths"],num_return_sequences=n,
                  pad_token_id=TOKEN.pad_token_id,use_cache=True)
        eos = self.model.generation_config.eos_token_id
        stops = set(eos if isinstance(eos,list) else [eos])
        completions = []
        for j, generated in enumerate(out[:,width:].tolist()):
            end = next((k+1 for k,x in enumerate(generated) if x in stops), len(generated))
            toks = generated[:end]
            text = TOKEN.decode(toks,skip_special_tokens=True)
            i = ids[j//n]
            completions.append((i,seq[j//n],toks,text,parse(text)==labels[i]))
        return completions

    def grad(self, step, tag):
        self.on()
        seed = CFG["seed"]+step*100
        ids = np.random.default_rng(seed).choice(training,8,replace=False).tolist()
        items = self.sample(ids,4,seed)
        r = np.array([x[-1] for x in items],dtype=float).reshape(-1,4)
        adv = ((r-r.mean(1,keepdims=True))/(r.std(1,keepdims=True)+1e-6)).flatten()
        self.model.zero_grad(set_to_none=True)
        for (i,q,a,_,_),w in zip(items,adv):
            if w==0: continue
            ids_tensor = torch.tensor(q+a,device=self.d)[None,:]
            logits = self.model(ids_tensor,use_cache=False,logits_to_keep=len(a)+1).logits[0,:-1]
            loss = torch.nn.functional.cross_entropy(logits.float(),ids_tensor[0,-len(a):])
            (loss*(w/len(items))).backward()
        if not any(p.grad is not None for p in self.ps):
            for p in self.ps: p.grad=torch.zeros_like(p)
        assert all(p.grad is not None for p in self.ps)
        record(f"train-{self.d}.jsonl",dict(step=step,tag=tag,ids=ids,correct=int(r.sum()),
               mixed=int((r.std(1)>0).sum()),tokens=sum(len(x[2]) for x in items),
               answers=[x[3] for x in items]))

    @torch.no_grad()
    def update(self, arm, measure):
        self.on()
        self.t += 1
        beta, b2 = CFG["b1"],CFG["b2"]
        corr1, corr2 = 1-beta**self.t, 1-b2**self.t
        # FP32 chunk reductions avoid bf16 overflow and large peak temporaries.
        def chunks():
            for p,w,m,v in zip(self.ps,self.master,self.m,self.v):
                for a in range(0,p.numel(),1048576):
                    s = slice(a,a+1048576)
                    yield (p.view(-1)[s], w.view(-1)[s], m.view(-1)[s], v.view(-1)[s],
                           p.grad.view(-1)[s].float())
        norm2=torch.zeros((),device=self.d)
        for _,_,_,_,g in chunks():
            norm2+=g.square().sum()
        norm=norm2.sqrt().item()
        clip=min(1.,1./(norm+1e-6))
        sizes=torch.zeros(2,device=self.d)
        for _,_,m,v,g in chunks():
            g.mul_(clip)
            m.lerp_(g,1-beta)
            v.mul_(b2).addcmul_(g,g,value=1-b2)
            if measure:
                den=(v/corr2).sqrt().add_(CFG["eps"])
                sizes[0]+=(m/den).square().sum()
                sizes[1]+=((1-beta)*g/den).square().sum()
        full,fresh=sizes.sqrt().tolist()
        scale=full/fresh if arm=="matched" and fresh else 1.
        for p,w,m,v,g in chunks():
            num=m if arm=="carry" else g.mul_(clip*(1-beta)*scale)
            den=(v/corr2).sqrt().add_(CFG["eps"])
            w.addcdiv_(num,den,value=-CFG["lr"]/corr1)
            p.copy_(w)
        self.model.zero_grad(set_to_none=True)
        return dict(step=self.t,arm=arm,gradient_norm=norm,full_norm=full*CFG["lr"]/corr1,
                    fresh_norm=fresh*CFG["lr"]/corr1,scale=scale)

    def evaluate(self, fork, name):
        self.on()
        scores = []
        for j,panel in enumerate(banks):
            data = []
            for k in range(0,len(panel),CFG["eval_batch"]):
                items=self.sample(panel[k:k+CFG["eval_batch"]],1,900000+j*1000+k)
                data.extend(dict(id=i,text=text,correct=ok,tokens=len(a)) for i,q,a,text,ok in items)
            Path(f"eval-{fork}-{name}-{j}.json").write_text(json.dumps(data))
            scores.append(sum(i["correct"] for i in data)/len(data))
        return scores

def main():
    assert torch.cuda.device_count()>=3
    torch.set_num_threads(1)
    arms=["carry","fresh","matched"]
    nets=[Learner(d) for d in range(3)]
    base=nets[0]
    Path("hardware.json").write_text(json.dumps(dict(torch=torch.__version__,
        transformers=transformers.__version__,python=platform.python_version(),cfg=CFG,
        hardware=[torch.cuda.get_device_name(d) for d in range(3)],params=sum(p.numel() for p in base.ps))))
    results=[]
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        for fork in CFG["forks"]:
            while base.t<fork-1:
                base.grad(base.t+1,"trunk")
                base.update("carry",False)
            base.grad(fork,"shared")
            torch.cuda.synchronize(base.d)
            for other in nets[1:]:
                other.copy_from(base)
                torch.cuda.synchronize(other.d)
            # All copied arrays must agree before a candidate is applied.
            fingerprints=[]
            for net in nets:
                fingerprints.append([digest(t) for t in (net.ps[2],net.ps[2].grad,
                                      net.master[2],net.m[2],net.v[2])])
            assert fingerprints[0]==fingerprints[1]==fingerprints[2]
            location = Path("weights") / f"fork-{fork}"
            save_weights(location / "source", base.model.named_parameters(), base.master, base.t)
            def run(item):
                net,arm=item
                delta=net.update(arm,True)
                save_weights(location / arm / "immediate", net.model.named_parameters(), net.master, net.t)
                for s in range(fork+1,fork+1+CFG["horizon"]):
                    net.grad(s,f"{fork}-{arm}")
                    net.update("carry",False)
                save_weights(location / arm / "evaluated", net.model.named_parameters(), net.master, net.t)
                return delta,net.evaluate(fork,arm)
            branches=list(pool.map(run,zip(nets,arms)))
            paired(fork, arms, banks, rows)
            result=dict(fork=fork,branches=dict(zip(arms,branches)),sample_hashes=fingerprints[0])
            results.append(result)
            record("forks.jsonl",result)
            print(result,flush=True)
    Path("elapsed.txt").write_text(str(time.monotonic()-start))
if __name__=="__main__": main()
