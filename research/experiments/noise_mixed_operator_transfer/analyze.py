import json,collections,numpy as np,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent
rows=[json.loads(f.read_text()) for f in (R/'results').glob('p*.json')]
p1=[r for r in rows if r['phase']==1];p2=[r for r in rows if r['phase']==2]
assert len(p1)==32
trigger=bool(int((R/'phase2-trigger.txt').read_text()))
assert trigger==any(r['qualified'] and r['eval']['mixed-d2-enum']['greedy']/r['eval']['mixed-d2-enum']['n']<.99 for r in p1)
assert len(p2)==(64 if trigger else 0)
for seed in range(171,179):
    t={r['mode']:r for r in p1 if r['seed']==seed};assert len(t)==4
    assert t['fixed']['fork_prefix']==t['noise30']['fork_prefix']
    assert t['ce']['fork_prefix']==t['ce_noise']['fork_prefix']
    for k in ('attempts','forward_node_ticks','backward_node_ticks'):
        assert len({r['counts'][k] for r in t.values()})==1
    if trigger:
        for mode in t:
            rs=[r for r in p2 if r['mode']==mode and r['seed']==seed];assert len(rs)==2
            assert len({r['fork'] for r in rs})==1 and rs[0]['fork']==t[mode]['checkpoint_sha']
            for k in ('attempts','forward_node_ticks','backward_node_ticks'):assert len({r['counts'][k] for r in rs})==1
for b in p1[0]['eval']:assert len({r['eval'][b]['bank_sha256'] for r in rows})==1
modes=['fixed','noise30','ce','ce_noise']
banks=['hom0-d3-enum','hom1-d3-enum','mixed-d2-enum','mixed-d3-uniform','mixed-d3-balanced','mixed-d8-uniform','mixed-d8-balanced','mixed-irregular256','mixed-dag100','flip-d3','flip-d8','flip-dag100']
def metric(r,b):
    e=r['eval'][b]
    return 100*(e['pair_both']/(e['n']/2) if b.startswith('flip') else e['greedy']/e['n'])
def means(rs):
    return [f'{np.mean([metric(r,b) for r in rs]):.2f}' if rs else '—' for b in banks]
def render(title,groups):
    md=['',f'## {title}','','| Arm | n | qualified | '+' | '.join(banks)+' |','|---|---:|---:|'+'---:|'*len(banks)]
    for name,rs in groups:
        md.append(f'| {name} | {len(rs)} | {sum(r["qualified"] for r in rs)} | '+' | '.join(means(rs))+' |')
    return md
md=['# Mixed min/RPS shared-operator transfer','','All figures are greedy root percentages, except flip banks which count **both answers correct** in matched pairs. Qualification requires every primitive entry and >=99% exact per class on homogeneous depth3 enumeration. Means across paired independent checkpoints, not independent input cases. Fixed native evaluation horizon six ticks, OOD 2(D+1).','',
'The initial training distribution contains only trees whose gates all have the same operator tag. The same recurrent weights are shared between both operators.']
md+=render('Phase 1: all independently trained endpoints',[(m,[r for r in p1 if r['mode']==m]) for m in modes])
md+=render('Phase 1: qualified endpoints only (descriptive)',[(m,[r for r in p1 if r['mode']==m and r['qualified']]) for m in modes])
md+=['','## Per-seed qualification and composition','', '| Mode | Seed | min primitive /9 | RPS primitive /9 | min worst-class % | RPS worst-class % | mixed depth2 % | mixed depth8 balanced % | qualified |','|---|---:|---:|---:|---:|---:|---:|---:|---|']
for r in sorted(p1,key=lambda r:(r['mode'],r['seed'])):
    e=r['eval'];a,b=[100*min(np.array(e[f'hom{k}-d3-enum']['correct_by_class'])/e[f'hom{k}-d3-enum']['classes']) for k in [0,1]]
    md.append(f'| {r["mode"]} | {r["seed"]} | {e["hom0-d1-enum"]["greedy"]} | {e["hom1-d1-enum"]["greedy"]} | {a:.2f} | {b:.2f} | {metric(r,"mixed-d2-enum"):.2f} | {metric(r,"mixed-d8-balanced"):.2f} | {r["qualified"]} |')
md+=['',f'Phase-2 trigger fired: {trigger}.']
if trigger:
    md+=render('Phase 2: matched extra training',[(f'{m}/{label}',[r for r in p2 if r['mode']==m and r['mixed']==mix]) for m in modes for label,mix in [('hom',False),('mixed',True)]])
    md+=render('Phase 2: phase-1-qualified checkpoints only',[(f'{m}/{label}',[r for r in p2 if r['mode']==m and r['mixed']==mix and any(q['qualified'] and q['seed']==r['seed'] and q['mode']==r['mode'] for q in p1)]) for m in modes for label,mix in [('hom',False),('mixed',True)]])
    md+=['','## Paired effect of mixed exposure (percentage points: mixed − homogeneous)','','| Mode | '+ ' | '.join(banks)+' |','|---|'+'---:|'*len(banks)]
    for m in modes:
        a=[r for r in p2 if r['mode']==m and r['mixed']];b={r['seed']:r for r in p2 if r['mode']==m and not r['mixed']}
        md.append('| '+m+' | '+' | '.join(f'{np.mean([metric(r,k)-metric(b[r["seed"]],k) for r in a]):+.2f}' for k in banks)+' |')
md+=['','## Audit','',f'{len(p1)} initial endpoints, {len(p2)} continuation endpoints. Common prefix hashes agree for each ordinary/noise objective pair. Continuations start at exact common checkpoint hash (model + optimizer); budgets agree within pairs. Evaluation bank SHA-256 hashes agree across all checkpoints. Full per-class and intermediate-node counts and weights in results. No training or evaluation noise outside the specified training arm.']
(R/'RESULTS.md').write_text('\n'.join(md)+'\n')
print('\n'.join(md[:25]))
structured=[json.loads(f.read_text()) for f in (R/'structured').glob('p*.json')]
if structured:
    assert len(structured)==len(rows)
    for f in (R/'structured').glob('p*.json'):
        z=json.loads(f.read_text());assert z['source_sha256']==hashlib.sha256((R/'results'/f.name).read_bytes()).hexdigest()
    for b in structured[0]['eval']:assert len({r['eval'][b]['bank_sha256'] for r in structured})==1
    md+=['','## Fully reachable structured DAG (111 nodes, depth 15)','',
    'Every gate belongs to the root ancestor cone. The eight leaves feed 12 cyclic-neighbor layers and a final balanced reduction. Inputs unconditionally uniform or exactly class-balanced by rejection. Matched flips must change truth at root, preserve all leaves/topology and the root operator; both graphs mixed. All phase endpoints evaluated.','',
    '| Arm | n | Uniform root % | Balanced root % | Uniform all-gate % | Matched pair BOTH % |','|---|---:|---:|---:|---:|---:|']
    for ph,mix in [(1,None),(2,False),(2,True)]:
        for m in modes:
            z=[r for r in structured if r['phase']==ph and r['mixed']==mix and r['mode']==m]
            if not z:continue
            vals=[np.mean([metric(r,b) for r in z]) for b in ('structured-dag-uniform','structured-dag-balanced')]
            g=100*np.mean([r['eval']['structured-dag-uniform']['all_gates']/r['eval']['structured-dag-uniform']['n'] for r in z])
            pair=np.mean([metric(r,'flip-structured-dag') for r in z])
            md.append(f'| p{ph}/{m}/{mix} | {len(z)} | {vals[0]:.2f} | {vals[1]:.2f} | {g:.2f} | {pair:.2f} |')
md+=['','## Jointly qualified pairs (not independent-arm selection)','',
'Qualification is evaluated on each phase-1 endpoint. Restrict to seeds whose ordinary and noisy arms both qualify; descriptive conditional check, not primary result.','',
'| Objective | n paired | Bank | Ordinary % | Noise % | Noise wins |','|---|---:|---|---:|---:|---:|']
for a,b in [('fixed','noise30'),('ce','ce_noise')]:
    A={r['seed']:r for r in p1 if r['mode']==a};B={r['seed']:r for r in p1 if r['mode']==b}
    seeds=sorted(s for s in A if A[s]['qualified'] and B[s]['qualified'])
    for k in ('mixed-d2-enum','mixed-d8-balanced','mixed-dag100','flip-d8','flip-dag100'):
        av=[metric(A[s],k) for s in seeds];bv=[metric(B[s],k) for s in seeds]
        md.append(f'| {a}/{b} | {len(seeds)} | {k} | {np.mean(av):.2f} | {np.mean(bv):.2f} | {sum(y>x for x,y in zip(av,bv))} |')
md+=['','## Exposure accounting','',
'Depth remains matched across extension arms. Half the examples are mixed only at depth 2 or 3; depth 1 cannot contain both operators. Thus roughly one third, not one half, of all extension trajectories are mixed. Counts reconstructed from exact per-batch depth RNG.','',
'| Seed | Depth 2/3 updates /1200 | Mixed training tasks /28800 |','|---|---:|---:|']
for seed in range(171,179):
    rng=np.random.default_rng(seed+10000);n=0
    for t in range(1,4201):
        d=int(rng.integers(1,min(3,1+(t-1)//300)+1));rng.integers(2**63)
        if t>3000 and d>=2:n+=1
    md.append(f'| {seed} | {n} | {12*n} |')
md+=['','## Conclusions and limits','',
'Phase-1 homogeneous primitive competence does not imply perfect mixed expression evaluation. Noise helps some transfer metrics, particularly matched operator-change pairs and shared DAGs, but automatic compositionality remains weak. Phase-2 shallow mixed exposure raises native mixed accuracy sharply; noise gives greater deep transfer after exposure, especially with terminal-label supervision. The fully reachable DAG is substantially harder than the randomly connected DAG, suggesting root ancestor complexity is consequential. Even the strongest CE-noise mixed arm reaches ~87% on balanced structured DAG roots and ~78% on matched flips; this is not a universal composite executor. The strongest RL mixed arm reaches ~68% and ~33% respectively. No new hyperparameter tuning or post-hoc seed exclusion.']
(R/'RESULTS.md').write_text('\n'.join(md)+'\n')
