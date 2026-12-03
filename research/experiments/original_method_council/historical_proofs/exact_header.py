from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import os, subprocess,json,re,time
HERE=Path(__file__).resolve().parent
BASE=Path('/scratch/memoozd/rrl/restriction-rl')
ML=BASE/'verifier/DeepSeek-Prover-V1.5/mathlib4'
LEAN=BASE/'lean/elan/toolchains/leanprover--lean4---v4.9.0-rc1/bin/lean'
HEADER="""import Mathlib
import Aesop

set_option maxHeartbeats 0

open BigOperators Real Nat Topology Rat

"""
env=dict(os.environ,LEAN_PATH=':'.join(map(str,[ML/'.lake/build/lib',*sorted(ML.glob('.lake/packages/*/.lake/build/lib'))])))
ALLOWED={'propext','Classical.choice','Quot.sound'}
FORBIDDEN=re.compile(r'(?m)\b(?:sorry|admit|axiom|unsafe)\b|^\s*(?:import|theorem|lemma|def|abbrev|namespace|section|end|set_option|#\w+)\s')
panel=json.loads((HERE/'blind_panel.json').read_text())
def check(args):
 i,w,k,b=args; t=time.monotonic()
 if FORBIDDEN.search(b):return i,k,dict(accepted=False,reason='lexical')
 p=HERE/'exact_checks'/f'{i:02d}-{k}.lean';p.parent.mkdir(exist_ok=True)
 content=HEADER+w['statement'].rstrip()+'\n'+'\n'.join('  '+line if line.strip() else '' for line in b.splitlines())+'\n#print axioms '+w['theorem']+'\n'
 p.write_text(content)
 try:
  q=subprocess.run([str(LEAN),str(p)],env=env,capture_output=True,text=True,timeout=180)
  output=q.stdout+q.stderr;p.with_suffix('.txt').write_text(output)
  m=re.search(rf"'{re.escape(w['theorem'])}' depends on axioms: \[([^\]]*)\]",output)
  n=re.search(rf"'{re.escape(w['theorem'])}' does not depend on any axioms",output)
  axioms=set(x.strip() for x in m.group(1).split(',') if x.strip()) if m else set()
  ok=q.returncode==0 and bool(m or n) and axioms<=ALLOWED
  return i,k,dict(accepted=ok,reason='verified' if ok else 'lean_rejected_or_axiom_audit',returncode=q.returncode,axioms=sorted(axioms),elapsed_seconds=time.monotonic()-t)
 except subprocess.TimeoutExpired:
  return i,k,dict(accepted=False,reason='timeout',elapsed_seconds=time.monotonic()-t)
jobs=[(i,w,k,b) for i,w in enumerate(panel) for k,b in w['bodies'].items()]
with ThreadPoolExecutor(max_workers=4) as pool:
 for i,k,r in pool.map(check,jobs):
  panel[i].setdefault('exact_header',{})[k]=r
  print(i,k,r,flush=True)
(HERE/'exact_results.json').write_text(json.dumps(panel,indent=2,ensure_ascii=False)+'\n')
