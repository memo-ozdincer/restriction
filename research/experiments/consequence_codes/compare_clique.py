import json
from compare_native import bfs
from invariant import allroots,base
roots=allroots()
satrows=[json.loads(r) for r in (base/'invariants.jsonl').read_text().splitlines() if not json.loads(r)['structural']]
for i,(root,sat) in enumerate(zip(roots,satrows,strict=True)):
    result=bfs(root,'/tmp/rrl-code-native-clique')
    assert not sat['witness'] and set(sat['steps'][-1]['mobile'])=={b for s in result['steps'] for b in s['release']}
    with (base/'clique.jsonl').open('w' if i==0 else 'a') as f:print(json.dumps(dict(seed=i-1,result=result)),file=f)
compare=[]
for method in ('bfs','clique','clique','bfs'):
    r=bfs(roots[12],f'/tmp/rrl-code-native-{method}')
    compare.append(dict(method=method,result=r))
(base/'clique_timing.json').write_text(json.dumps(compare))
