"""Independent bit-parallel DIMACS checker, reverse-flip enumeration and upstream replay."""
import collections
import json
import re
import subprocess
import sys
from pathlib import Path
from analysis import load,hit

def parse(path):
    cnf=[]
    for l in path.read_text().splitlines():
        if l.strip().startswith('%'):break
        if not l or l[0] in 'cp':continue
        c=list(map(int,l.split()))
        if len(c)==4:
            assert c[-1]==0 and len(set(map(abs,c[:3])))==3
            cnf.append(c[:3])
    assert len(cnf)==1065
    return cnf

def audit_formula(path,rows,original):
    cnf=parse(path)
    masks=[[0,0,0] for _ in range(251)]
    negative=[0,0,0]
    for i,cl in enumerate(cnf):
        for j,v in enumerate(cl):
            masks[abs(v)][j]|=1<<i
            if v<0:negative[j]|=1<<i
    all_cl=(1<<len(cnf))-1
    def init(bits):
        p=negative.copy()
        for v,b in enumerate(bits,1):
            if b=='1':
                for j in range(3):p[j]^=masks[v][j]
        return p
    def apply(p,v):return [p[j]^m for j,m in enumerate(masks[v])]
    def falses(p):return all_cl^(p[0]|p[1]|p[2])
    def policy(p,cl):
        old=falses(p)
        scores={}
        for l in cl:
            v=abs(l)
            score=(falses(apply(p,v))&~old).bit_count()
            scores[v]=(0.9+score)**-2.06
        z=sum(scores.values())
        return {v:x/z for v,x in scores.items()}
    audited=[]
    for r in rows:
        assert falses(init(r['end'])).bit_count()==r['remaining']
        if r['trigger']<0:continue
        p=init(r['pre']);false=falses(p)
        assert false.bit_count()==1
        if r['arm']==0:
            cl=cnf[false.bit_length()-1]; probs=policy(p,cl)
            neutral=[v for v in range(1,251) if falses(apply(p,v))==false]
            assert len(neutral)==r['neutral']
            forward={(v,x) for v in neutral for x in probs if not falses(apply(apply(p,v),x))}
            assert len({v for v,x in forward})==r['two_flip']
            lower=upper=0.
            repaired=[]
            for x,prob in probs.items():
                u=apply(p,x); fails=falses(u)
                assert fails
                clauses=[cnf[i] for i in range(len(cnf)) if (fails>>i)&1]
                choices={abs(l) for l in clauses[0] if not falses(apply(u,abs(l)))}
                assert all(choices.issubset(set(map(abs,c))) for c in clauses)
                chances=[sum(b for v,b in policy(u,c).items() if v in choices) for c in clauses]
                lower+=min(chances)*prob;upper+=max(chances)*prob
                repaired.extend((x,v) for v in sorted(choices))
            assert {(x,v) for v,x in forward}<=set(repaired)
            if repaired:
                audited.append(dict(formula=r['formula'],seed=r['seed'],neutral_pairs=sorted(forward),
                    native_pairs=repaired,lower=lower,upper=upper,remaining_flips=r['flips']-r['trigger'],solved=hit(r)))
        for v in r['trace']:p=apply(p,v)
        if r['flips']-r['trigger']<=64:assert falses(p)==falses(init(r['end'])) and p==init(r['end'])
    base=next(r for r in rows if r['arm']==0)
    proc=subprocess.run([original,'-a','-t1','-m10000',str(path),str(base['seed'])],capture_output=True,text=True)
    assert proc.returncode==(10 if hit(base) else 0)
    assert int(re.search(r'numFlips\s*:\s*(\d+)',proc.stdout)[1])==base['flips']
    if hit(base):
        lits=[int(v) for line in proc.stdout.splitlines() if line.startswith('v ') for v in line[2:].split()]
        assert ''.join('1' if v>0 else '0' for v in lits)==base['end']
    return audited

if __name__=='__main__':
    root=Path(sys.argv[1]); original=sys.argv[2]
    for panel in ['discovery','heldout']:
        groups=collections.defaultdict(list)
        for r in load(panel):groups[r['formula']].append(r)
        audits=[]
        for idx,rows in groups.items():
            audits+=audit_formula(next(root.rglob(f'uf250-0{idx}.cnf')),rows,original)
        Path(panel+'-pairs.json').write_text(json.dumps(audits,indent=1)+'\n')
        positive=[r for r in audits if r['neutral_pairs']]
        print(panel,len(groups),len(audits),len(positive),min(r['lower'] for r in positive),max(r['upper'] for r in positive))
