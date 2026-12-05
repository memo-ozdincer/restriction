"""Small domain-specific proof-language checker and deterministic train-side selection.
The trusted mathematical rules are explicit in THEORY.md. This is not Lean, SMT, or LLM.
"""
import json,pathlib,itertools,math
P=pathlib.Path(__file__).resolve().parent
# Polynomial normal form in GF(2), checking distributivity over an arbitrary summand.
def plus(a,b):return a^b
def times(a,b):
 out=set()
 for x in a:
  for y in b:
   z=tuple(sorted(x+y));out^={z}
 return out
X={('row_target_j',)};Y={('row_control_j',)};PJL={('projection_jl',)}
assert times(plus(X,Y),PJL)==plus(times(X,PJL),times(Y,PJL))
# Hence by arbitrary finite summation, (target+control)P = target P + control P.
# Unchanged rows are immediate. Each generator maps to one generator/noop on projected graph.
# Graph-distance triangle then gives every projected distance <= length of original path.
# Transpose and inverse map each generator to a generator (in reversed path order).
# Maximum of any finite set of admissible lower bounds is admissible.
ORIENTS=[(0,),(0,1),(0,2),(0,1,2,3)]
def check(c):
 if c['rule']=='projection':
  assert c.get('family')=='kernel_line_support_group'
  n=c['n'];w=c['support_size'];assert n>=2 and 1<=w<=n
  return 'all_n_where_group_exists'
 if c['rule']=='orientation':
  assert c['op'] in ('identity','transpose','inverse','inverse_transpose')
  check(c['sub']);return 'admissible_symmetry'
 if c['rule']=='max':
  assert c['children'];[check(z) for z in c['children']]
  return 'admissible_max'
 if c['rule']=='old_bound':
  assert c['name']=='verified_BFJ_plus_MC_baseline'
  return 'trusted_archived_theorem'
 raise ValueError(c)
def candidate(n,mask,orientation_family,combine):
 children=[]
 for j in ORIENTS[orientation_family]:
  for w in range(1,n+1):
   if mask>>(w-1)&1:children.append(dict(rule='orientation',op=('identity','transpose','inverse','inverse_transpose')[j],sub=dict(rule='projection',family='kernel_line_support_group',n=n,support_size=w)))
 if combine:children.append(dict(rule='old_bound',name='verified_BFJ_plus_MC_baseline'))
 result=dict(rule='max',children=children);check(result);return result
rows=[json.loads(x) for x in (P/'grammar.jsonl').read_text().splitlines()]
res=[]
for n in (4,5):
 header=next(r for r in rows if r['n']==n and 'count'in r);cands=[r for r in rows if r['n']==n and 'mask'in r];assert len(cands)==4*((1<<n)-1) and not any(header['viol'])
 ntr,nte=header['count'];assert ntr and nte
 payload=[]
 for r in cands:
  mask=r['mask'];s=[i for i in range(1,n+1) if mask>>(i-1)&1];p=len(s);a=r['family']
  r['tables']=p;r['projection_probes']=sum(math.comb(n,w) for w in s)*len(ORIENTS[a]);r['certificate']=candidate(n,mask,a,True);r['pure_certificate']=candidate(n,mask,a,False)
  payload.append(r)
 selected=[]
 for budget in range(1,n+1):
  eligible=[r for r in payload if r['tables']<=budget]
  best=min(eligible,key=lambda r:(-r['train_tight'],r['projection_probes'],r['tables'],r['family'],r['mask']))
  result={k:best[k] for k in ('family','mask','tables','projection_probes','train_tight','test_tight')}
  result['train_rate']=best['train_tight']/ntr;result['test_rate']=best['test_tight']/nte;result['budget']=budget
  selected.append(result)
  print(n,'budget',budget,'selected',result,flush=True)
 res.append(dict(n=n,train_count=ntr,test_count=nte,baseline_train=header['base'][0]/ntr,baseline_test=header['base'][1]/nte,selected=selected,candidates=len(payload),all=payload))
(P/'proof_grammar.json').write_text(json.dumps(dict(trust='explicit mathematical inference rules and symbolic polynomial normalization; no general SMT or proof-assistant formalization',results=res),indent=1)+'\n')
