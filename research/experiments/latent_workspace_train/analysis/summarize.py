"""Audit register-family splits and paired final-token predictions. No trainer imports."""
import argparse
import ast
import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path

from verifier import run, statements

VARIABLES = ("x", "y", "z")
KEY = ("split", "id", "version", "var", "add")
IDENTITY = ("arm", "step", "visibility")


def structure(program, edited):
    forms = statements(program)[3:]
    encodings = []
    for order in itertools.permutations(range(3)):
        symbols = dict(zip(VARIABLES, order))
        skeleton = []
        for assignment in forms:
            dest = symbols[assignment.targets[0].id]
            value = assignment.value
            if isinstance(value, ast.Name):
                skeleton.append((dest, 1, symbols[value.id]))
            else:
                assert isinstance(value, ast.Constant) and type(value.value) is int
                skeleton.append((dest, 0, 0))
        encodings.append((symbols[edited], tuple(skeleton)))
    return min(encodings)


def audit_split(path):
    inputs = {}
    assigned = {}
    summary = {}
    for split in ("train", "dev", "test"):
        location = path / f"{split}.json"
        data = json.loads(location.read_text())
        changed = Counter()
        depths = Counter()
        ids = set()
        families = set()
        for row in data:
            assert row["id"] not in ids
            ids.add(row["id"])
            a, b = row["programs"]
            edits = [i for i, (old, new) in enumerate(zip(a, b)) if old != new]
            assert len(a) == len(b) == row["size"] + 3
            assert edits == [row["origin"]] and 0 <= edits[0] < 3
            edited = VARIABLES[edits[0]]
            for src in (a,b):
                name = statements(src)[edits[0]].targets[0].id
                assert name == edited
            canonical = structure(a, edited)
            assert canonical == structure(b, edited)
            assert canonical == ast.literal_eval(row["family"])
            if canonical in assigned:
                assert split == "train" and assigned[canonical][0] == split, (split, row["id"], assigned.get(canonical))
            families.add(canonical)
            assigned[canonical] = (split, row["id"])
            values = [[run(src)[v] for v in VARIABLES] for src in (a,b)]
            assert values == row["states"]
            differing = [i for i in range(3) if values[0][i] != values[1][i]]
            assert differing == row["changed"] and differing and edits[0] not in differing
            inputs[split, row["id"]] = row
            depths[row["size"]] += 1
            changed[len(differing)] += 1
        summary[split] = dict(n=len(data), unique_families=len(families), by_depth=depths, changed_register_counts=changed,
                              sha256=hashlib.sha256(location.read_bytes()).hexdigest())
    return inputs, summary


def read_evals(files, cases):
    by_arm = defaultdict(dict)
    for p in files:
        for line in p.read_text().splitlines():
            row = json.loads(line)
            key = tuple(row[k] for k in KEY)
            cell = tuple(row[k] for k in IDENTITY)
            split, case_id, version, var, add = key
            assert version in (0, 1) and var in range(3) and add in range(3)
            case = cases[split, case_id]
            truth = run(case["programs"][version])[VARIABLES[var]] + add
            assert truth == row["answer"] and 0 <= row["digit"] <= 9 and 0 <= row["p"] <= 1
            assert row["correct"] == (row["top"] == str(truth)), row
            if key in by_arm[cell]:
                assert row == by_arm[cell][key], (cell,key,"conflicting duplicate")
                continue
            by_arm[cell][key] = row
    for cell,rows in by_arm.items():
        actual_splits={s for s,*_ in rows}
        expected_splits={"test","dev"} if cell[1] in (0,192) else {"dev"}
        assert actual_splits==expected_splits,(cell,actual_splits)
        expected={(s,i,v,q,a) for s,i in cases if s in actual_splits
                  for v,q,a in itertools.product(range(2),range(3),range(3))}
        assert expected==set(rows),(cell,"missing or extra samples",len(expected ^ set(rows)))
    return by_arm


def bins(key, cases):
    split, i, version, var, add = key
    case = cases[split,i]
    depth = case['size']
    yield 'all'
    yield 'native_questions' if add < 2 else 'new_questions'
    yield f'add{add}'
    yield 'native_depth' if depth <=4 else 'new_depth'
    yield f'depth{depth}'
    yield ('seen_depth' if depth<=4 else 'new_depth')+'_'+('native_questions' if add<2 else 'new_questions')


def panel(rows,cases):
    subsets=defaultdict(dict)
    for key,row in rows.items():
        for label in bins(key,cases):
            subsets[key[0],label][key]=row
    output = {}
    for (split,label),entries in sorted(subsets.items()):
        singles=Counter()
        pairs=defaultdict(dict)
        suites=defaultdict(list)
        families=defaultdict(list)
        failed=Counter()
        for (s,i,v,q,a),row in entries.items():
            singles['n']+=1
            singles['correct']+=row['correct']
            singles['digit_correct']+=row['digit']==row['answer']
            pairs[i,q,a][v]=row
            suites[i,v].append(row)
            families[i].append(row)
            if not row['correct']:
                failed[row['top']]+=1
        out=dict(single=singles,suite=dict(n=len(suites),exact=sum(all(r['correct'] for r in group) for group in suites.values())),
                 family=dict(n=len(families),exact=sum(all(r['correct'] for r in group) for group in families.values())),
                 common_wrong_outputs=failed.most_common(3),pairs={})
        for changed in (False,True):
            counts = Counter()
            by_family = defaultdict(Counter)
            for i,q,a in pairs:
                v=pairs[i,q,a]
                assert set(v)=={0,1}
                old,new=v[0],v[1]
                if (old['answer']!=new['answer'])!=changed:
                    continue
                counts['n']+=1
                counts['both_correct']+=old['correct'] and new['correct']
                counts['digit_both_correct']+=old['digit']==old['answer'] and new['digit']==new['answer']
                counts['changed_prediction']+=old['top']!=new['top']
                counts['changed_digit']+=old['digit']!=new['digit']
                by_family[i]['n']+=1
                by_family[i]['both']+=old['correct'] and new['correct']
            if by_family:
                counts['mean_family_both_correct']=sum(v['both']/v['n'] for v in by_family.values())/len(by_family)
                counts['families']=len(by_family)
            out['pairs']['changed' if changed else 'invariant']=counts
        output[f'{split}/{label}']=out
    return output


def blind_baseline(cases):
    trained = defaultdict(Counter)
    for (split,_),case in cases.items():
        if split != "train":
            continue
        for values in case['states']:
            for q in range(3):
                for a in range(3):
                    trained[q,a][values[q]+a] += 1
    modes={k:min(x for x,n in c.items() if n==max(c.values())) for k,c in trained.items()}
    rows={}
    for (s,i),c in cases.items():
        if s=='train':
            continue
        for v,q,a in itertools.product(range(2),range(3),range(3)):
            gold=c['states'][v][q]+a
            guess=modes[q,a]
            rows[s,i,v,q,a]={'answer':gold,'top':str(guess),'digit':guess,'correct':guess==gold}
    return dict(mode_by_query={f'{q}+{a}':v for (q,a),v in modes.items()},metrics=panel(rows,cases))


def arm_pairs(left,right,cases,only_changed=True):
    assert set(left)==set(right)
    totals=defaultdict(Counter)
    witnesses={}
    for k in sorted(left):
        s,i,v,q,a=k
        if v or (q in cases[s,i]['changed']) != only_changed:
            continue
        twin=(s,i,1,q,a)
        l=[left[k],left[twin]]
        r=[right[k],right[twin]]
        flags=(all(z['correct'] for z in l),all(z['correct'] for z in r))
        name={ (True,True):'both',(False,False):'neither',(True,False):'left_only',(False,True):'right_only'}[flags]
        for binname in bins(k,cases):
            totals[s+'/'+binname][name]+=1
        if flags[0]!=flags[1]:
            label=f"{s}/depth{cases[s,i]['size']}/"+('native' if a<2 else 'new')+'/'+name
            if label not in witnesses:
                witnesses[label]=dict(family=i,version_sources=cases[s,i]['programs'],var=VARIABLES[q],add=a,
                                      truth=[z['answer'] for z in l],left=[z['top'] for z in l],right=[z['top'] for z in r])
    return dict(cells=dict(totals),witnesses=witnesses)


def main(data,results,output):
    cases,splits=audit_split(data)
    all_rows=read_evals(sorted(results.glob("eval-*.jsonl")),cases)
    assert all_rows, "No evaluation JSONL files"
    metrics = {}
    for (arm,step,access),rows in all_rows.items():
        metrics[f"{arm}-{step}-{access}"]=panel(rows,cases)
    comparisons={}
    for access in ['full','sealed','blind']:
        left=('sealed',192,access)
        right=('full',192,access)
        if left in all_rows and right in all_rows:
            comparisons[f'sealed-trained_vs_full-trained_at_{access}']=arm_pairs(all_rows[left],all_rows[right],cases)
    cross={}
    if all((train,192,access) in all_rows for train in ['sealed','full'] for access in ['sealed','full']):
        for s_bin,measure in metrics['sealed-192-sealed'].items():
            contrasts={}
            for access in ['sealed','full']:
                left=metrics[f'sealed-192-{access}'][s_bin]['pairs']['changed']
                right=metrics[f'full-192-{access}'][s_bin]['pairs']['changed']
                assert left['n']==right['n']
                contrasts[access]=(left.get('both_correct',0)-right.get('both_correct',0))/left['n']
            cross[s_bin]={**contrasts,"sealed_minus_full_interaction":contrasts['sealed']-contrasts['full']}
    blind_faults=[]
    for cell,rows in all_rows.items():
        if cell[-1]!='blind':
            continue
        for (s,i,v,q,a),row in rows.items():
            if v:continue
            twin=rows[s,i,1,q,a]
            if twin['top']!=row['top'] or twin['digit']!=row['digit']:
                blind_faults.append([cell,s,i,q,a])
    record=dict(splits=splits,metrics=metrics,paired_training=comparisons,interaction=cross,
                blind_changed_predictions=blind_faults,blind_reference=blind_baseline(cases))
    output.write_text(json.dumps(record,indent=2)+'\n')
    return record


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for flag in ['data','results','output']:
        parser.add_argument('--'+flag,type=Path,required=True)
    args=parser.parse_args()
    main(args.data,args.results,args.output)
