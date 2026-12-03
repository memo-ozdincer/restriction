import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import tempfile
from epfl import ACTIONS, HERE, STATS, sha

def main():
    p=argparse.ArgumentParser()
    p.add_argument('tools',type=Path)
    tools=p.parse_args().tools.resolve()
    abc=tools/'abc'/'abc'
    rc=tools/'abc'/'abc.rc'
    benches=tools/'epfl-benchmarks'
    raw=json.loads((HERE/'epfl.json').read_text())
    def run(r):
        root,=benches.glob('*/'+r['name']+'.aig')
        prefixes={():['root']}
        def add(seq,label):
            prefixes.setdefault(tuple(seq),[]).append(label)
        add(r['best']['seq'],'best')
        add(r['greedy']['seq'],'greedy')
        if r['alias']:
            _,p,q,a,*_=r['alias']
            add(p,'alias_a');add(q,'alias_b');add(p+[a],'alias_a_step');add(q+[a],'alias_b_step')
        res=[]
        for pref,labels in prefixes.items():
            for suffix in (['resyn2']*3,['compress2rs'],['dc2']):
                with tempfile.TemporaryDirectory() as tmp:
                    tmp=Path(tmp)
                    cmd=[f'source "{rc}"',f'read_aiger "{root}"','strash']
                    cmd.extend(ACTIONS[i] for i in pref)
                    cmd+=['print_stats']
                    for a in suffix:cmd+=[a,'print_stats']
                    cmd += ['write_aiger -s final.aig',f'cec "{root}" final.aig']
                    file=tmp/'script.abc'
                    file.write_text('\n'.join(cmd)+'\n')
                    q=subprocess.run([abc,'-s','-f',file],cwd=tmp,capture_output=True,text=True,check=True)
                    output=q.stdout+q.stderr
                    assert 'Networks are equivalent' in output and 'NOT EQUIVALENT' not in output.upper(),output[-1000:]
                    stats=[list(map(int,m.groups())) for m in STATS.finditer(output)]
                    assert len(stats)==len(suffix)+1
                    res.append(dict(labels=labels,prefix=pref,suffix=suffix,stats=stats,sha=sha(tmp/'final.aig'),cec=True))
        return dict(name=r['name'],rows=res)
    with ThreadPoolExecutor(4) as pool:result=list(pool.map(run,raw['results']))
    (HERE/'downstream.json').write_text(json.dumps(result,indent=1)+'\n')
    for r in result:
        print(r['name'],[(x['labels'],x['suffix'][0],x['stats'][-1]) for x in r['rows'] if 'root' in x['labels'] or 'best' in x['labels']])
if __name__=='__main__':
    main()
