import subprocess, json, gzip, pathlib, time
import concurrent.futures
root=pathlib.Path(__file__).resolve().parent
hist=root.parent/'open_code_departure'
ref=[int(s,16) for s in (hist/'published31.txt').read_text().splitlines() if not s.startswith('$')]
rows=json.loads((hist/'audit.json').read_text())['new_rows']
def execute(j):
    id,args,state=j
    start=time.monotonic()
    raw=subprocess.run(['/tmp/rrl-consequence-switch',*map(str,args)],input=' '.join(map(str,state)),capture_output=True,check=True,text=True).stdout
    lines=raw.splitlines()
    a,b=[[int(v) for v in l.split()[1:]] for l in [lines[0],lines[-1]]]
    for code in [a,b]:
        assert len(set(code))==len(code) and all(v.bit_count()==args[1] for v in code)
        assert all((v^w).bit_count()>=2*(args[1]-args[2]+1) for i,v in enumerate(code) for w in code[:i])
    return dict(id=id,args=args,elapsed=time.monotonic()-start,start=a,end=b,sweeps=[[int(v) for v in l.split()[1:]] for l in lines[1:-1]])
jobs=[('root',(31,6,3,1,2,1),ref)]
for idx,r in enumerate(rows):
    code=list(ref);code[r['i']]=r['a'];code[r['j']]=r['b']
    jobs.append((f'neighbor-{idx}',(31,6,3,1,2,1),code))
for n,k,t in [(13,3,2),(15,3,2),(19,3,2),(12,4,3),(14,4,3),(16,4,3)]:
    for seed in range(41,49):
        for mode in range(2):jobs.append((f'p{n}-{k}-{seed}-{mode}',(n,k,t,seed,mode,12),[]))
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    res=list(pool.map(execute,jobs))
with gzip.GzipFile(root/'results.json.gz','wb',mtime=0) as out:out.write(json.dumps(res).encode())
for r in res[:17]: print(r['id'],len(r['end']),r['sweeps'][0][5:9])
for n in (13,15,19,12,14,16):
    rr=[r for r in res[17:] if r['args'][0]==n]
    print(n, sum(len(r['start']) for r in rr[::2]),[[len(r['end']) for r in rr if r['args'][4]==m] for m in (0,1)])
