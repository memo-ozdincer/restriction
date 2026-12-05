"""Fixed audit; binary scores in units of probability throughout."""
import hashlib
import json
import re
from pathlib import Path

import numpy as np

FORKS=(8,16,24,32)
ARMS=("carry","matched")
AUDIT=Path(__file__).resolve().parent
ROOT=AUDIT.parent
BOOT=10000
ANSWER=re.compile(r"####\s*([+-]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.0+)?)\s*[.!]?\s*$")


def read(path):
    return json.loads(path.read_text())


def lines(path):
    return [json.loads(x) for x in path.read_text().splitlines()]


def parse(text):
    m=ANSWER.search(text)
    return int(m[1].replace(",","").split(".")[0]) if m else None


def selection(a,b):
    # (fork, arm, question); carry wins selection ties.
    picks=a.mean(-1).argmax(1)
    chosen=b[np.arange(len(picks)),picks]
    fixed=b.mean(axis=(0,2))
    gain=chosen.mean()-max(fixed)
    return float(gain),picks


def selection_audit(a,b):
    rng=np.random.default_rng(51001)
    gain,picks=selection(a,b)
    conditional=[]
    reselected=[]
    for _ in range(BOOT):
        ib=rng.integers(b.shape[-1],size=b.shape[-1])
        ia=rng.integers(a.shape[-1],size=a.shape[-1])
        bb=b[:,:,ib]
        conditional.append(selection(a,bb)[0])
        reselected.append(selection(a[:,:,ia],bb)[0])
    reverse=selection(b,a)[0]
    return dict(gain=gain, choices=[ARMS[i] for i in picks],
                fixed_arm_scores=b.mean(axis=(0,2)).tolist(),
                confirmed_paired_ci=np.quantile(conditional,[.025,.975]).tolist(),
                reselect_paired_ci=np.quantile(reselected,[.025,.975]).tolist(),
                same_bank_oracle_gain=float(b.mean(-1).max(1).mean()-max(b.mean((0,2)))),
                reverse_gain=reverse,twofold_gain=(reverse+gain)/2)


def specialization(scores):
    # [arm,draw,problem]. Compare independent halves to avoid estimating
    # reproducibility from the variance of just one empirical success rate.
    rates=scores.reshape(2,2,4,-1).mean(2)
    d1,d2=rates[0]-rates[1]
    pos,neg=d1>=.25,d1<=-.25
    pa,pb=scores.mean(1)
    a_only,b_only=pa*(1-pb),pb*(1-pa)
    # Within an arm use all distinct ordered draw pairs, without self-pairs.
    intra=pa*(1-pa)*8/7+pb*(1-pb)*8/7
    excess=a_only+b_only-intra
    def metrics(idx):
        p,n=pos[idx],neg[idx]
        x,y=d1[idx],d2[idx]
        return [y[p].mean() if p.any() else -1.,
                -y[n].mean() if n.any() else -1.,
                np.mean((x-x.mean())*(y-y.mean())),excess[idx].mean()]
    rng=np.random.default_rng(51002)
    bounds=np.quantile([metrics(rng.integers(len(d1),size=len(d1))) for _ in range(BOOT)],
                       .0125,axis=0)
    return dict(carry_only=float(a_only.mean()),matched_only=float(b_only.mean()),
                within_arm_unique_each_direction=(rates.mean(1)*(1-rates.mean(1))*8/7).mean(1).tolist(),
                group_sizes=[int(pos.sum()),int(neg.sum())],
                metric_order=["carry_favored_confirm","matched_favored_confirm","centered_cov","excess_disagreement"],
                point=metrics(np.arange(len(d1))),lower=bounds.tolist(),
                passed=bool(min(pos.sum(),neg.sum())>=10 and (bounds>0).all())),d1,d2


def main():
    questions=lines(ROOT/"train.jsonl")
    orig={}
    banks={}
    for fork in FORKS:
        for j in range(2):
            rows=lines(ROOT/f"paired-{fork}-{j}.jsonl")
            ids=[x["id"] for x in rows]
            assert ids==banks.setdefault(j,ids) and len(set(ids))==len(ids)==128
            for row in rows:
                q=questions[row["id"]]
                assert hashlib.sha256(q["question"].encode()).hexdigest()==row["question_sha256"]
                for item in row["arms"].values():
                    assert item["id"]==row["id"] and item["correct"]==(parse(item["text"])==parse(q["answer"]))
            orig[fork,j]=[[row["arms"][arm]["correct"] for row in rows] for arm in ARMS]
    assert not set(banks[0]) & set(banks[1])
    a,b=(np.array([orig[f,j] for f in FORKS]) for j in range(2))
    sel=selection_audit(a,b)
    registered=read(ROOT/"summary.json")
    assert abs(sel["gain"]-registered["confirmed_gain"])<1e-12
    sel["supported"]=registered["passed"] and sel["confirmed_paired_ci"][0]>0
    (AUDIT/"selection.json").write_text(json.dumps(sel,indent=2))
    train=[lines(ROOT/f"train-{d}.jsonl") for d in range(3)]
    rollout={}
    specs={}
    ids=banks[0]+banks[1]
    with (AUDIT/"problem-deltas.jsonl").open("w") as out:
        for fork in FORKS:
            rollout[fork]=[]
            for step in range(fork+1,fork+4):
                aa,bb=([r for r in train[d] if r["tag"]==f"{fork}-{arm}" and r["step"]==step]
                       for d,arm in ((0,"carry"),(2,"matched")))
                assert len(aa)==len(bb)==1 and aa[0]["ids"]==bb[0]["ids"]
                x,y=aa[0]["answers"],bb[0]["answers"]
                assert len(x)==len(y)==32
                reward_flips=sum((parse(u)==parse(questions[i]["answer"]))!=(parse(v)==parse(questions[i]["answer"]))
                       for i,u,v in zip(np.repeat(aa[0]["ids"],4),x,y,strict=True))
                rollout[fork].append(dict(step=step,text_disagreements=sum(u!=v for u,v in zip(x,y)),
                                          reward_flips=reward_flips,n=32))
            scores=np.zeros((2,8,len(ids)),dtype=bool)
            for arm in range(2):
                rs=lines(AUDIT/f"samples-{fork}-{arm}.jsonl")
                assert len(rs)==8*len(ids)
                for draw in range(8):
                    chunk=rs[draw*len(ids):(draw+1)*len(ids)]
                    assert [r["id"] for r in chunk]==ids and all(r["draw"]==draw for r in chunk)
                    for k,r in enumerate(chunk):
                        assert r["seed"]==12000000+FORKS.index(fork)*100000+arm*10000+draw*1000+(k//16)*16
                        assert r["correct"]==(parse(r["text"])==parse(questions[r["id"]]["answer"]))
                    scores[arm,draw]=[r["correct"] for r in chunk]
            specs[fork],d1,d2=specialization(scores)
            for k,i in enumerate(ids):
                out.write(json.dumps(dict(fork=fork,id=i,delta_first=d1[k],delta_second=d2[k]))+"\n")
    result=dict(selection=sel,specialization=specs,rollout=rollout,
                divergence={f:read(AUDIT/f"divergence-{f}.json") for f in FORKS},
                close_selector=not sel["supported"],composition_eligible=any(s["passed"] for s in specs.values()))
    (AUDIT/"audit-result.json").write_text(json.dumps(result,indent=2))
    print(json.dumps({k:result[k] for k in ("close_selector","composition_eligible")}))


if __name__=="__main__":
    main()
