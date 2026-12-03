import contextlib,io,itertools,json,runpy,sys,time
from pathlib import Path
from invariant import solve,allroots,base,hist

# Reuse the released enumerator's scan function; do not execute its batch launcher.
source=(hist/'components.py').read_text().split('seen=set()\nwith open')[0]
import os
os.chdir(hist)
ns={}
exec(compile(source,str(hist/'components.py'),'exec'),ns)
# Separate timings from normal report hashing or startup; both use exactly the same compiled frontier.
code=allroots()[12]
start=time.monotonic();original=ns['scan'](11);t1=time.monotonic()-start
start=time.monotonic();bounded=solve(code);t2=time.monotonic()-start
assert original['states']==94016 and original['exhaustive'] and not original.get('hit')
assert bounded['status']=='False'
assert sorted(code[j] for j in set(range(159))-set(bounded['steps'][-1]['mobile']))==original['frozen']
(base/'comparison.json').write_text(json.dumps(dict(instance=11,bfs_seconds=t1,target_seconds=t2,states=original['states'],directed_edges=original['edges'],target=bounded)))
