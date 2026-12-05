"""Single-device preregistered private instruction recovery assay."""
import copy
import hashlib
import itertools
import json
import os
import platform
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

CFG = dict(seed=20261205, init=7511, stage_steps=400, joint_steps=800, lr=.012, batch=128,
           b_checks=[10,25,50,100,200,400], width=48, embed=16, rank=4, repair_steps=180,
           repair_lr=.015, retention_weight=3., banksize=256, depths=[6,9], histories=4,
           scope="single H100 FP32", draws_per_root=1)
KINDS = ("A","B","AB","BA","BAB")
COUNTS = {}
device = "cuda"
torch.set_float32_matmul_precision("highest")
torch.backends.cuda.matmul.allow_tf32 = False
torch.backends.cudnn.allow_tf32 = False
torch.use_deterministic_algorithms(True)
basis = torch.eye(8,device=device)
all_codes = list(itertools.permutations(range(4)))
private_ids = np.random.default_rng(CFG["seed"]+1).choice(24,4,replace=False).tolist()
rng_schema=np.random.default_rng(CFG["seed"]+2)
maps = []
while len(maps)<12:
    perm = rng_schema.permutation(8)
    move = np.zeros(8,dtype=int)
    move[perm[::2]]=perm[1::2]
    move[perm[1::2]]=perm[::2]
    if move.tolist() not in maps:
        maps.append(move.tolist())
schema=torch.tensor(maps,device=device).reshape(3,4,8)
saved={}
start=time.monotonic()

def book(code):
    out=schema.clone()
    out[0]=schema[0,list(all_codes[code])]
    return out

class Policy(nn.Module):
    def __init__(self):
        super().__init__()
        self.op=nn.Parameter(torch.randn(4,CFG["embed"])*.25)
        self.alphabet=nn.Parameter(torch.randn(3,CFG["embed"])*.25)
        self.h=nn.Linear(CFG["embed"],CFG["width"])
        self.read=nn.Linear(CFG["width"],64)
    def features(self):
        return self.h(self.alphabet[:,None]+self.op[None,:]).tanh()
    def forward(self):
        return self.read(self.features()).reshape(3,4,8,8).softmax(-1)

class Adapter(nn.Module):
    def __init__(self,source):
        super().__init__()
        self.source=copy.deepcopy(source).requires_grad_(False)
        self.left=nn.Linear(CFG["width"],CFG["rank"],bias=False)
        self.right=nn.Linear(CFG["rank"],64,bias=False)
        nn.init.zeros_(self.right.weight)
    def forward(self):
        h=self.source.features()
        return (self.source.read(h)+self.right(self.left(h))).reshape(3,4,8,8).softmax(-1)

def fresh():
    torch.manual_seed(CFG["init"])
    return Policy().to(device)

def bank(seed,n,length,kind):
    rng=np.random.default_rng(seed)
    split=np.zeros(length,dtype=int)
    if kind=="B": split[:]=1
    if kind=="C": split[:]=2
    if kind=="AB": split[length//2:]=1
    if kind=="BA": split[:length//2]=1
    if kind=="BAB":
        split[:length//3]=1
        split[2*length//3:]=1
    return torch.as_tensor(rng.integers(0,4,(n,length))+4*split,device=device)

def run_program(table,ops):
    table=table.reshape(-1,8,8)
    out=table[ops[:,0]]
    for op in ops.T[1:]:
        out=out.bmm(table[op])
    return out

def target(codebook,ops):
    table=codebook.reshape(-1,8)
    out=table[ops[:,0]]
    for op in ops.T[1:]:
        out=table[op].gather(1,out)
    return out

def check_verifier():
    ops=bank(4401,64,9,"BAB")
    for c in private_ids:
        key=book(c)
        codes=key.cpu().tolist()
        for seq,truth in zip(ops.cpu().tolist(),target(key,ops).cpu().tolist()):
            # Trace destination back to its source through self-inverse moves.
            back=[]
            for dest in range(8):
                pos=dest
                for word in reversed(seq):
                    pos=codes[word//4][word%4][pos]
                back.append(pos)
            assert [back.index(src) for src in range(8)]==truth

def nll(pred,y):
    return -pred.gather(-1,y.unsqueeze(-1)).clamp_min(1e-12).log().mean()

def record(name,steps,examples):
    d=COUNTS.setdefault(name,dict(steps=0,programs=0))
    d["steps"]+=steps
    d["programs"]+=examples

def save_model(name,mod):
    saved[name]={k:v.detach().cpu().clone() for k,v in mod.state_dict().items()}

def train(mod,rule,kinds,n,stream,callback=None):
    opt=torch.optim.Adam(mod.parameters(),lr=CFG["lr"])
    for i in range(1,n+1):
        # Paired streams across all histories; no RNG consumed by any scored panel.
        kind=kinds[(i-1)%len(kinds)]
        length=1+(i-1)%3
        ops=bank(stream+i,CFG["batch"],length,kind)
        y=target(rule,ops)
        loss=nll(run_program(mod(),ops),y)
        opt.zero_grad()
        loss.backward()
        opt.step()
        if callback is not None and i in CFG["b_checks"]:
            callback(i,mod)
    record("fit_"+"".join(kinds),n,CFG["batch"]*n)
    return opt

@torch.no_grad()
def score(table,rule,depth,kinds=KINDS,stream=50000):
    rows={}
    for j,k in enumerate(KINDS):
        if k not in kinds: continue
        ops=bank(stream+depth*31+j,CFG["banksize"],depth,k)
        pred=run_program(table,ops)
        y=target(rule,ops)
        p=pred.gather(-1,y.unsqueeze(-1)).squeeze(-1)
        rows[k]=dict(exact=float((pred.argmax(-1)==y).all(-1).float().mean()),
                     mean_logprob_register=float(p.clamp_min(1e-12).log().mean()))
        record("evaluated_"+k,0,len(ops))
    return rows

@torch.no_grad()
def code_evidence(table):
    ops=bank(770014,256,7,"AB")
    pred=run_program(table,ops).argmax(-1)
    ys=torch.stack([target(book(c),ops) for c in private_ids])
    exact=(ys==pred.unsqueeze(0)).all(-1)
    results=[]
    for i in range(4):
        results.append([None if i==j else float(exact[i, (ys[i]!=ys[j]).any(-1)].float().mean())
                        for j in range(4)])
    return results

@torch.no_grad()
def evaluate(table,rule):
    return dict(depths={d:score(table,rule,d) for d in CFG["depths"]},own_vs_decoy=code_evidence(table))

def restore(late,rule,mode):
    torch.manual_seed(22014)
    model=Adapter(late).to(device)
    opt=torch.optim.Adam([*model.left.parameters(),*model.right.parameters()],lr=CFG["repair_lr"])
    with torch.no_grad(): frozen=late()[1].detach()
    for i in range(CFG["repair_steps"]):
        t=model()
        ops=bank(370000+i,CFG["batch"],3,"A")
        p=run_program(t,ops)
        anchor=F.kl_div(t[1].clamp_min(1e-12).log(),frozen,reduction="sum")/32
        if mode=="blind":
            paired=bank(420000+i,CFG["batch"],1,"A")
            augmented=torch.cat([ops,paired,paired],dim=1)
            p_extended=run_program(t,augmented)
            agreement=F.mse_loss(p,p_extended)
            # Identical instructions undo each other for every possible code.
            roundtrip=t[0].bmm(t[0])
            restore_loss=-roundtrip.diagonal(dim1=-2,dim2=-1).clamp_min(1e-12).log().mean()+agreement
        elif mode=="entropy":
            restore_loss=-(p*p.clamp_min(1e-12).log()).sum(-1).mean()
        else:
            assert mode=="labeled"
            restore_loss=nll(p,target(rule,ops))
        loss=restore_loss+CFG["retention_weight"]*anchor
        opt.zero_grad()
        loss.backward()
        opt.step()
    record("repair_"+mode,CFG["repair_steps"],CFG["batch"]*CFG["repair_steps"])
    return model

@torch.no_grad()
def decoded(t):
    # Dictionary-informed rival. One choice among all 24 maps, no target labels.
    like=[float(t[0].gather(-1,book(c)[0].unsqueeze(-1)).clamp_min(1e-12).log().sum()) for c in range(24)]
    chosen=int(np.argmax(like))
    out=t.clone()
    out[0]=F.one_hot(book(chosen)[0],8).float()
    return chosen,like,out

def main():
    check_verifier()
    report=dict(config=CFG, private_ids=private_ids,schema=maps,gpu=torch.cuda.get_device_name(),
                torch_version=torch.__version__,python=platform.python_version(),job=os.environ["SLURM_JOB_ID"],
                lineages=[],never_A={})
    chosen_times=set()
    for line,c in enumerate(private_ids):
        rule=book(c)
        joint=fresh()
        train(joint,rule,["A","B"],CFG["joint_steps"],1000000)
        jscore=score(joint(),rule,6,stream=70000)
        joint_ok=all(v["exact"]>=.90 for v in jscore.values())
        mod=fresh()
        train(mod,rule,["A"],CFG["stage_steps"],2000000)
        early=copy.deepcopy(mod)
        base=score(early(),rule,5,["A","B"],stream=80000)
        row=dict(code=c,joint_gate=jscore,joint_ok=joint_ok,old_gate=base,checkpoints={},arms={})
        save_model(f"{line}_early",early)
        save_model(f"{line}_joint",joint)
        qualified=[]
        def inspect(step,cur):
            measures=score(cur(),rule,5,["A","B"],stream=80000)
            row["checkpoints"][step]=measures
            if (not qualified and joint_ok and base["A"]["exact"]>=.9 and base["B"]["exact"]<=.5 and
                measures["B"]["exact"]>=.9 and base["A"]["exact"]-measures["A"]["exact"]>=.3):
                qualified.append((step,copy.deepcopy(cur)))
        train(mod,rule,["B"],CFG["stage_steps"],3000000,inspect)
        row["qualified"]=bool(qualified)
        row["arms"]["joint"]=evaluate(joint(),rule)
        row["arms"]["early"]=evaluate(early(),rule)
        row["arms"]["final"]=evaluate(mod(),rule)
        if qualified:
            step,late=qualified[0]
            row["selected_B_step"]=step
            chosen_times.add(step)
            save_model(f"{line}_late",late)
            row["arms"]["late"]=evaluate(late(),rule)
            cfit,ll,db=decoded(late())
            row["dictionary_id"]=cfit
            row["dictionary_loglik"]=ll
            row["arms"]["dictionary"]=evaluate(db,rule)
            with torch.no_grad():
                hybrid=late().clone()
                hybrid[0]=early()[0]
            row["arms"]["parent_executor"]=evaluate(hybrid,rule)
            for alpha in (.25,.5,.75):
                mix=copy.deepcopy(late)
                with torch.no_grad():
                    for p,q in zip(mix.parameters(),early.parameters()):
                        p.lerp_(q,alpha)
                row["arms"][f"interp_{alpha}"]=evaluate(mix(),rule)
            for mode in ("blind","entropy","labeled"):
                model=restore(late,rule,mode)
                save_model(f"{line}_{mode}",model)
                row["arms"][mode]=evaluate(model(),rule)
        report["lineages"].append(row)
        print("lineage",line,"code",c,"joint",joint_ok,"qualified",bool(qualified),
              "step",row.get("selected_B_step"),flush=True)
    # Common never-A trajectory, C neutral then B, identical compute and B stream.
    never=fresh()
    dummy=book(0)
    train(never,dummy,["C"],CFG["stage_steps"],2000000)
    snapshots={}
    def check_never(i,m):
        if i in chosen_times or i==CFG["stage_steps"]:
            snapshots[i]=copy.deepcopy(m)
    train(never,dummy,["B"],CFG["stage_steps"],3000000,check_never)
    for step,cur in snapshots.items():
        r={}
        for mode in ("late","blind","entropy"):
            net=cur if mode=="late" else restore(cur,None,mode)
            r[mode]=[evaluate(net(),book(c)) for c in private_ids]
        report["never_A"][step]=r
    report["counts"]=COUNTS
    report["elapsed_sec"]=time.monotonic()-start
    torch.save(saved,"states.pt")
    Path("result.json").write_text(json.dumps(report,allow_nan=False))
    print("done",report["elapsed_sec"],flush=True)

if __name__=="__main__":
    main()
