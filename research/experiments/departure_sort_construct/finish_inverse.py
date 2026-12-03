import json,subprocess,tempfile
from pathlib import Path
from inverse import restrict,row,here
from adjudicate import data,go
from neutral import screen
from reduce import pack
summary=json.loads((here/'inverse.json').read_text())
core,_=restrict(8)
t,e=summary['redundant'][0];core[t].remove(e)
out=[]
for r in summary['rows']:
    if r['result']!='sorted':continue
    rank=r['rank']
    for cap in range(7,1+sum(x is not None for x in r['tests'][-1]['edges'])):
        trial=row((core,rank,cap))
        out.append(trial)
        if trial['result']=='sorted':
            gate=trial['tests'][-1]['edges']
            lift=lambda i:i+int(i>=rank)
            net=[[(lift(i),lift(j)) for i,j in l] for l in core]
            for t,a in enumerate(gate):
                if a is not None:net[t].append(tuple(sorted((a,rank))))
            with tempfile.NamedTemporaryFile(mode='w',suffix='.net') as f:
                f.write('28 13\n'+'\n'.join(str(len(l))+' '+' '.join(f'{a} {b}' for a,b in l) for l in net)+'\n');f.flush()
                subprocess.run(['/tmp/rrl-dsc-verify',f.name,'1'],check=True)
            trial['verified_binary_inputs']=2**28;trial['net']=net
            if sum(map(len,net))==159:
                root=json.loads((here.parent/'sort28_window/network.json').read_text())
                normalized=lambda network:pack(28,[e for l in network for e in l])
                trial['new_asap']=normalized(net)!=normalized(root)
                if trial['new_asap']:
                    tag=f'inverse28r{rank}'
                    data(28,net,tag);screen(tag,tag,False);go(tag)
            print(rank,cap,sum(map(len,net)),flush=True)
            break
(here/'inverse_minimum.json').write_text(json.dumps(out))
