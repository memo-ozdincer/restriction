"""Post-run expressibility and independent integer verification. Never imported by learner."""
import hashlib,json,pathlib,sys
import run
sys.path.insert(0,'../tree_polynomial_discovery')
from verify_results import graph_record
from environment import path_tree,tree_id
r=json.load(open('results.json'))
records=0
for x in r:
 for t in x['train']+x['heldout']:
  c=dict(n=t['n'],family='independence',index=t['index'],required=1,score='raw')
  v=graph_record(t['code'],c)
  assert v['hit']==t['hit'] and v['score']==t['raw'] and v['id']==t['id']
  records+=1
  if x['mode']=='raw':
   assert t['id']==tree_id(t['n'],path_tree(t['n'])[1])
  if x['mode']=='normalized':
   assert t['id']==tree_id(t['n'],[(0,j) for j in range(1,t['n'])])
# Post-run manually translated existence family, not a learner input.
o=('%',('-', 'j',1),('//','n',3))
p=('?',o,('?',('%',o,2),('-','j',o),('-','j',1)),0)
assert run.size(p)==31
witness=[]
for t in run.TRAIN+run.TEST:
 a=run.verify(p,t);assert a['hit']
 c=dict(n=a['n'],index=a['index'],family='independence',required=1,score='raw')
 assert graph_record(a['code'],c)['hit']
 witness.append(a)
def sha(f):return hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()
out=dict(records_independently_verified=records,witness_program=p,witness_program_nodes=run.size(p),witness=witness,results_sha256=sha('results.json'),runner_sha256=sha('run.py'))
pathlib.Path('audit.json').write_text(json.dumps(out,indent=2)+'\n')
print(records,'champion records checked, all five witness tasks achieved')
