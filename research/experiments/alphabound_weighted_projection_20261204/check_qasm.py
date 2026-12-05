import hashlib,json,sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'consequence_routing'))
from run import parse,replay
root=Path(sys.argv[1])
rows=json.load(open(here.parent/'consequence_routing/scale.json'))['circuits']
routes={r['name']:r for r in json.load(open(here/'parity_route.json'))}
out=[]
for r in rows:
 name=r['name'];path=root/('small' if name.endswith('10') else 'large')/name/(name+'.qasm')
 n,g=parse(path)
 assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256']
 assert list(map(list,g))==r['interactions']
 cost=replay(n,g,routes[name]['events'])
 assert cost==routes[name]['cost']==routes[name]['lower']
 print(name,'actual original QASM SHA match, all',len(g),'decomposed gates, swap optimum',cost)
 out.append(dict(name=name,width=n,sha256=r['sha256'],gates=len(g),cost=cost))
(here/'qasm_recheck.json').write_text(json.dumps(out,indent=1)+'\n')
