"""Read-only exact historical composition search; see PLAN.md."""
from collections import defaultdict, Counter
from pathlib import Path
import json, re, textwrap, hashlib
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[3]
INPUT=REPO/'artifacts/failed-proof-corpora/internal-recovery/restriction-rl/runs'

def body(s):
    s=re.sub(r'\n?\s*```\s*$', '', s)
    return textwrap.dedent(s.strip('\n')).rstrip()
def cuts(s):
    lines=s.splitlines()
    indices=[i for i,l in enumerate(lines) if l and not l[0].isspace() and not l.startswith(('--','/-','-/','```'))]
    for j in range(2,len(indices)-1):
        i=indices[j]
        yield '\n'.join(lines[:i]),'\n'.join(lines[i:]),j,len(indices)-j
def ident(row):
    return {k:row[k] for k in ('theorem_name','theorem_hash','candidate_index','proposal_id','proof_hash')}
def main():
    allrows=defaultdict(lambda: defaultdict(dict)); sourcehash={}
    for p in sorted(INPUT.glob('*/artifacts/proofs/*.jsonl')):
        arm=p.parents[2].name.split('-')[1]
        sha=hashlib.sha256()
        with p.open('rb') as f:
            for line in f:
                sha.update(line); r=json.loads(line)
                if not (0<=r['candidate_index']<128): continue
                if r['timed_out'] or not (r['correct'] or r['failure_class']=='lean_rejected'): continue
                b=body(r['proof'])
                if not b: continue
                k=(r['theorem_name'],r['theorem_statement'],r['context'])
                # exact resolved duplicates: preserve earliest draws, track contradictory outcomes
                key=(b,r['correct'])
                d=allrows[k][arm]
                if key not in d or r['candidate_index']<d[key]['candidate_index']:
                    d[key]=ident(r)
        sourcehash[arm]={'path':str(p.relative_to(REPO)),'sha256':sha.hexdigest()}

    counts=defaultdict(Counter); witnesses=[]
    for k,groups in sorted(allrows.items()):
        name,statement,context=k
        positive={}; negative=set()
        for arm,d in sorted(groups.items()):
            for (b,good),r in d.items():
                if good: positive.setdefault(b,(arm,r))
                else: negative.add(b)
        contradiction=set(positive)&negative
        for b in contradiction: del positive[b]
        for arm,d in sorted(groups.items()):
            fail={b:r for (b,g),r in d.items() if not g and r['candidate_index']<64 and b not in contradiction}
            own_success64={b for (b,g),r in d.items() if g and r['candidate_index']<64 and b not in contradiction}
            own_success128={b for (b,g),r in d.items() if g and b not in contradiction}
            pmap=defaultdict(list); smap=defaultdict(list)
            for b,r in fail.items():
                for pre,suf,_,_ in cuts(b):
                    pmap[pre].append(b); smap[suf].append(b)
            counts[arm]['eligible_distinct_failed_bodies']+=len(fail)
            counts[arm]['known_reference_distinct_successes']+=len(positive)
            found=False
            for b,(refarm,refrow) in positive.items():
                options=[]
                for pre,suf,a,z in cuts(b):
                    if pre not in pmap or suf not in smap: continue
                    for fb in pmap[pre]:
                        for gb in smap[suf]:
                            if fb==gb: continue
                            # prefer larger min half; distinct proof identities; stable deterministic.
                            options.append((min(a,z),a+z,fb,gb,pre,suf,a,z))
                if not options: continue
                found=True
                _,_,fb,gb,pre,suf,a,z=sorted(options,key=lambda x:(-x[0],-x[1],x[2],x[3]))[0]
                counts[arm]['witness_success_bodies']+=1
                if b not in own_success64: counts[arm]['absent_from_arm64']+=1
                if b not in own_success128: counts[arm]['absent_from_arm128']+=1
                if not own_success128: counts[arm]['witness_unsolved_root']+=1
                witnesses.append(dict(arm=arm,theorem=name,statement=statement,context=context,reference_arm=refarm,reference=refrow,sources=[fail[fb],fail[gb]],prefix_source=fb,suffix_source=gb,accepted=b,pre=pre,suf=suf,top_level_blocks=[a,z],split_options=len(options),absent64=b not in own_success64,absent128=b not in own_success128,unsolved128=not own_success128))
            if found: counts[arm]['witness_theorems']+=1
            counts[arm]['distinct_theorems']+=1
    out={'source_hashes':sourcehash,'counts':dict(counts),'witnesses':witnesses}
    (ROOT/'results.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(out['counts'],indent=2))
    for w in sorted(witnesses,key=lambda w:(not w['unsolved128'],not w['absent128'],-min(w['top_level_blocks']),w['theorem']))[:10]:
        print(w['arm'],w['theorem'],w['top_level_blocks'],w['absent128'],w['unsolved128'])
        print('A:\n'+w['prefix_source']+'\nB:\n'+w['suffix_source']+'\nC:\n'+w['accepted'])
if __name__=='__main__':main()
