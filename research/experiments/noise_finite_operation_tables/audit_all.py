"""Cross-panel audits: exact artifact counts, paired budgets and source manifests."""
import collections,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent.parent
def files(d,sub='results'):
 return [json.loads(f.read_text()) for f in (R/d/sub).glob('*.json')]
def group(rs,key):
 g=collections.defaultdict(list)
 for r in rs:g[key(r)].append(r)
 return g
def same(xs,fn):assert len({fn(r) for r in xs})==1
p='noise_capacity_comparison';rs=files(p);assert len(rs)==399
for k,z in group(rs,lambda r:(r['domain'],r['seed'],r['width'],r['untied'])).items():
 m={r['mode']:r for r in z};assert len(m)==len(z)
 for a,b in [('fixed','noise30'),('ce','ce_noise'),('fixed','noise10')]:
  if b in m:assert m[a]['fork']==m[b]['fork'],(k,a,b)
 for c in ('attempts','forward_node_ticks','backward_node_ticks'):same(z,lambda r:r['counts'][c])
 for e in z[0]['eval']:
  same(z,lambda r:r['eval'][e]['node_ticks']);same(z,lambda r:tuple(r['eval'][e]['labels']))
print('capacity audit',len(rs))
p='noise_frozen_scale'
for sub,num in [('results',256),('supplement/results',72)]:
 rs=files(p,sub);assert len(rs)==num
 for k,z in group(rs,lambda r:r['spec']).items():
  assert len(z)==8;same(z,lambda r:r['meta']['bank_sha256']);same(z,lambda r:r['node_ticks'])
 print(sub,num,'frozen banks matched')
# Semantic equivalence controls include equal target arrays and gate relabeling.
rs=files(p);z=[r for r in rs if r['kind']=='add' and r['width']==64 and r['style']=='prefix']
same(z,lambda r:r['meta']['input_output_sha256'])
for k,g in group(z,lambda r:(r['seed'],r['mode'])).items():
 m={r['transform']:r for r in g};assert len(m)==4
 for t in ('permute','junk'):
  assert m[t]['greedy_word']==m['none']['greedy_word'] and m[t]['greedy_bit']==m['none']['greedy_bit']
print('semantic-equivalent input/output hashes and relabel/junk greedy metrics match')
for p,sub,num in [('noise_semantic_extensions','results',84),('noise_semantic_extensions','matched/results',36),('noise_capacity_comparison','tiny/results',60)]:
 rs=files(p,sub);assert len(rs)==num
 for k,z in group(rs,lambda r:(r['kind'],r.get('size',r.get('width')))).items():
  if p=='noise_semantic_extensions' and sub=='results' and k[0].startswith('arity'):pass
  same(z,lambda r:r.get('bank_sha256',r.get('meta',{}).get('bank_sha256')))
 print(p,sub,num)
rs=files('noise_direct_circuit_learning');assert len(rs)==8
for r in rs:
 x=r['history'];banks=[v['bank_sha256'] if 'bank_sha256' in v else v['eval']['bank_sha256'] for v in x.values()];assert len(set(banks))==1
 steps=[v for k,v in x.items() if k.isdigit()];assert 1<=steps[0]['budget_ratio']<1.1 and 5<=steps[1]['budget_ratio']<5.1
print('direct audit',len(rs))
rs=files('noise_supervised_negative_controls');assert len(rs)==26
for r in rs:
 if 'config' in r:
  s=r['config']['seed'];old=json.loads((R/'noise_generalization_panel/results/noise_binary_sort/results'/f'fixed-{s}.json').read_text());assert r['task_sha256']==old['task_sha256']
 else:old=json.loads((R/'noise_graph_algorithms/results'/f'{r["domain"]}-{r["seed"]}-fixed.json').read_text())
 for k in ('attempts','forward_node_ticks','backward_node_ticks'):assert r['counts'][k]==old['counts'][k]
print('supervised controls match prior RL tasks and budgets',len(rs))
# Source provenance audit; snapshots are kept separately with exact hashes.
def manifest(path,mapper):
 for line in path.read_text().splitlines():
  h,f=line.split();q=mapper(f);assert hashlib.sha256(q.read_bytes()).hexdigest()==h,(path,q)
for p in ('noise_finite_operation_tables','noise_capacity_comparison'):
 manifest(R/p/'remote_sources.sha256',lambda f:R/p/f)
manifest(R/'noise_frozen_scale/remote_sources.sha256',lambda f:(R/'noise_generalization_panel/results/noise_nand_tree/results'/Path(f).name) if f.startswith('policies/') else R/'noise_frozen_scale'/f)
def combined(f):
 if '/' not in f:return R/'noise_frozen_scale'/f
 sub,rest=f.split('/',1);return R/({'semantic':'noise_semantic_extensions','direct':'noise_direct_circuit_learning','supplement':'noise_frozen_scale'}[sub])/rest
manifest(R/'noise_frozen_scale/combined_remote_sources.sha256',combined)
def census(f):
 if '/' not in f:return R/'noise_finite_operation_tables'/f
 sub,rest=f.split('/',1)
 if sub=='tiny' and rest.startswith('policies/'):return R/'noise_capacity_comparison/results'/Path(rest).name
 return R/('noise_finite_operation_tables' if sub=='census' else 'noise_capacity_comparison')/rest
manifest(R/'noise_finite_operation_tables/census_tiny_remote_sources.sha256',census)
def neg(f):
 if '/' not in f:return R/'noise_supervised_negative_controls'/f
 sub,rest=f.split('/',1);return R/('noise_supervised_negative_controls' if sub=='supervised' else 'noise_finite_operation_tables')/rest
manifest(R/'noise_supervised_negative_controls/remote_sources.sha256',neg)
def match(f):
 if f.startswith('policies/'):
  n=Path(f).name;return R/('noise_composition_extensions' if n.startswith('sets-') else 'noise_composition_discovery')/'results'/n
 return R/'noise_semantic_extensions'/f
manifest(R/'noise_semantic_extensions/matched_remote_sources.sha256',match)
print('all source manifest hashes match')
