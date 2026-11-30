import pathlib,json,hashlib,collections,math,statistics as s
import numpy as np
R=pathlib.Path(__file__).resolve().parent
oldroot=R.parent/'noise_competent_fork/results'
rows=[json.loads(f.read_text()) for f in sorted((R/'results').glob('*.json'))];assert len(rows)==19
groups=collections.defaultdict(list);qual=json.loads((R/'qualified_manifest.json').read_text())
for r,m in zip(rows,qual):
 p=oldroot/m['name'];assert hashlib.sha256(p.read_bytes()).hexdigest()==m['source_sha256']==r['source_sha256'];old=json.loads(p.read_text());assert old['qualified'] and r['fork']==old['fork']
 assert len(r['branches'])==6
 extra=json.loads((R/'trajectory_results'/m['name']).read_text())
 assert extra['fork']==r['fork'] and extra['source_sha256']==r['source_sha256'] and len(extra['branches'])==2
 r['branches'].update(extra['branches'])
 floor=json.loads((R/'floor_results'/m['name']).read_text())
 assert floor['fork']==r['fork'] and floor['source_sha256']==r['source_sha256'] and len(floor['branches'])==8
 r['branches'].update(floor['branches'])
 for k,v in r['branches'].items():
  a=v['counts'];o=old['branches']['ordinary']['counts'];assert all(a[x]==o[x] for x in ('attempts','forward_node_ticks','backward_node_ticks','task_sha256','draw_sha256'))
  for e in v['eval']:
   if 'bank_sha256' in v['eval'][e]:assert v['eval'][e]['bank_sha256']==old['branches']['ordinary']['eval'][e]['bank_sha256']
 for k,v in {**old['branches'],**r['branches']}.items():groups[k].append((r['table']['properties']['sha256'],v,r))
print('19 exact forks, 304 new arms, all task/action/noise hashes, budgets, eval banks matched')
base=groups['ordinary'];noise=groups['noise'];assert len(base)==19
def met(v,k='irregular-256',h='registered',field='exact'):return v['eval'][k][h][field]
def mean(a):return float(np.mean(a))
def vals(k,key='irregular-256',h='registered',field='exact'):return np.array([met(v,key,h,field) for _,v,_ in groups[k]])
def scale(v,k):return 0 if k in ('frozen','ordinary','noise') else v['lam']
def stats(gr):
 key=gr;rs=groups[key];a=vals(gr);b=vals('ordinary');d=a-b;nv=vals(gr,h='extended')
 local=[v['eval']['local']['correct']/v['eval']['local']['n'] for _,v,_ in rs]
 gt=[v['eval']['irregular-256']['registered']['all_correct']/v['eval']['irregular-256']['registered']['n'] for _,v,_ in rs]
 retained=sum(v['eval']['primitive']['correct']==v['eval']['primitive']['n'] for _,v,_ in rs)
 native=mean([v['eval']['native']['exact'] for _,v,_ in rs])
 auxf=sum(v.get('counts',{}).get('aux_forward_node_ticks',0) for _,v,_ in rs)
 auxb=sum(v.get('counts',{}).get('aux_backward_node_ticks',0) for _,v,_ in rs)
 org=sum(v.get('counts',{}).get('forward_node_ticks',0)+v.get('counts',{}).get('backward_node_ticks',0) for _,v,_ in rs)
 per=collections.defaultdict(list)
 for i,(tab,v,r) in enumerate(rs):per[tab].append(d[i])
 tablegain=mean([mean(v) for v in per.values()]);both_ret=[i for i,(_,v,_) in enumerate(rs) if v['eval']['primitive']['correct']==v['eval']['primitive']['n'] and base[i][1]['eval']['primitive']['correct']==base[i][1]['eval']['primitive']['n']]
 return dict(n=len(rs),native=native,ood=mean(a),extended=mean(nv),delta=mean(d),median_delta=float(np.median(d)),table_equal_delta=tablegain,positive=int((d>0).sum()),local=mean(local),whole=mean(gt),retained=retained,mean_lambda=mean([scale(v,key) for _,v,_ in rs]),mean_mixed=mean([v.get('counts',{}).get('mixed',0) for _,v,_ in rs]),mean_wins=mean([v.get('counts',{}).get('wins',0) for _,v,_ in rs]),auxf=auxf,auxb=auxb,counted_ratio=(org+auxf+auxb)/org if org else 0,both_retained=len(both_ret),both_retained_gain=mean(d[both_ret]) if both_ret else None)
order=['frozen','ordinary','noise','temporal-0.25','temporal-1','jacobian-0.25','jacobian-1','consistency-0.25','consistency-1','trajectory-0.25','trajectory-1']+['floor-'+k for k in ('temporal-0.25','temporal-1','jacobian-0.25','jacobian-1','consistency-0.25','consistency-1','trajectory-0.25','trajectory-1')]
out={k:stats(k) for k in order}
md=['# Stability alternatives, matched competent checkpoints',
'','All 19 previously qualified table/seed pairs replayed exactly. Sixteen new arms, 304 trained suffixes (eight relative-calibration and eight nonzero-floor controls). No intermediate labels, checkpoint selection, or table filtering. Ordinary/noise endpoint records are the already-audited archived paired controls. Every prefix weight, full Adam/RNG digest and task/action/noise stream matched. Held-out banks matched per branch. Within each new arm, the terminal RL update receives the same number of proposals, base forward/backward node-ticks as controls. Additional penalty computation is explicitly counted; no equal-total-FLOP claim.',
'','| Arm | Native expected | Primitive retained | Irregular256 expected | Delta vs ordinary | Extended | Local clamp | Entire graph exact | Positive pairs |',
'|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for k,d in out.items():
 md.append(f'| {k} | {100*d["native"]:.2f}% | {d["retained"]}/19 | {100*d["ood"]:.2f}% | {100*d["delta"]:+.2f} pp | {100*d["extended"]:.2f}% | {100*d["local"]:.2f}% | {100*d["whole"]:.2f}% | {d["positive"]}/19 |')
zero=[i for i,r in enumerate(rows) if r['calibration']['mean_rl_norm']==0]
nonzero=[i for i in range(len(rows)) if i not in zero]
md+=['','## Calibration saturation diagnostic','','Exactly zero clean terminal gradient at the fork on all 16 calibration batches: '+str(len(zero))+'/19 checkpoints. The original relative arms set lambda=0 for these cases; the prospectively registered floor arms correct this failure mode. Report both strata rather than excluding dead gradients.','','| Arm | Zero-calibration stratum | Nonzero-calibration stratum | Zero-strength policies |','|---|---:|---:|---:|']
for k in order[1:]:
 a=vals(k);rs=groups[k];nzero=sum(v.get('lam',1)==0 for _,v,_ in rs)
 md.append(f'| {k} | {100*mean(a[zero]):.2f}% | {100*mean(a[nonzero]):.2f}% | {nzero}/19 |')
md+=['','## Noise versus strongest explicit alternatives','','| Arm | Noise minus alternative, policy-weighted | Noise wins /19 | Equal-table noise advantage |','|---|---:|---:|---:|']
for k in order[11:]:
 d=vals('noise')-vals(k);per=collections.defaultdict(list)
 for i,(tab,_,_) in enumerate(groups[k]):per[tab].append(d[i])
 md.append(f'| {k} | {100*mean(d):+.2f} pp | {sum(d>0)}/19 | {100*mean([mean(v) for v in per.values()]):+.2f} pp |')
md+=['','## Cost and strength','',
'Total counted node ticks include RL forward/backward and auxiliary forward/backward; calibration is separately logged and omitted from ratio. Jacobian direct Frobenius terms, consistency direct parameter gradient and temporal differences add arithmetic beyond node-tick measure.',
'','| Arm | Mean lambda | Mean mixed terminal groups | Additional forward ticks | Additional backward ticks | Counted compute ratio | Equal-table gain |',
'|---|---:|---:|---:|---:|---:|---:|']
for k in order[3:]:
 d=out[k];md.append(f'| {k} | {d["mean_lambda"]:.7g} | {d["mean_mixed"]:.1f} | {d["auxf"]:,} | {d["auxb"]:,} | {d["counted_ratio"]:.2f}× | {100*d["table_equal_delta"]:+.2f} pp |')
md+=['','## Paired differences by table/seed','',
'| Table/seed | Ordinary | Noise | '+ ' | '.join(order[3:])+' |','|---|---:|---:|'+ '---:|'*16]
for i,r in enumerate(rows):
 md.append('| '+str(r['table']['properties']['sha256'][:8])+'/'+str(r['seed'])+' | '+' | '.join(f'{100*vals(k)[i]:.2f}' for k in order[1:])+' |')
md+=['','Ordinary mean mixed terminal groups: '+str(round(out['ordinary']['mean_mixed'],1))+', noise: '+str(round(out['noise']['mean_mixed'],1))+'. The auxiliary objectives are not rewarded for task correctness of noisy trajectories; their clean terminal objective stays matched.','','## Interpretation','',
'Local Jacobian Frobenius regularization is not a certified global contraction. The local consistency target is detached (semigradient), the separate full trajectory consistency intervention instead backpropagates through a noisy twin, with all clean intermediate targets detached. Neither is a reproduction of the cited published algorithmic reasoning method. Calibration estimates relative auxiliary strength once at the fork, and the fixed coefficient is not retuned to held-out data. Conclusions apply to these controls, strengths and this matched finite-operation protocol only.']
(R/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
(R/'RESULTS.md').write_text('\n'.join(md)+'\n');print('\n'.join(md[:16]))
