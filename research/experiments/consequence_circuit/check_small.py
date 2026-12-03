"""Independent four-wire BFS and batched verification of the local optimum boundary."""
import collections,random,subprocess,json,time
from pathlib import Path
D=Path(__file__).resolve().parent
I=(1,2,4,8)
gates=[8*c+t for c in range(4) for t in range(4) if c!=t]
def advance(s,a):
    v=list(s);v[a%8]^=v[a//8];return tuple(v)
def main():
    start=time.monotonic();paths={I:()};q=collections.deque([I])
    while q:
        s=q.popleft()
        for a in gates:
            nxt=advance(s,a)
            if nxt not in paths:paths[nxt]=paths[s]+(a,);q.append(nxt)
    assert len(paths)==20160
    rng=random.Random(7057);sample=set(rng.sample(list(paths),512));payload=[];expected=[]
    for i,(s,path) in enumerate(paths.items()):
        candidates=[path]
        if s in sample:
            t=rng.randrange(len(path)+1);a=rng.choice(gates);candidates.append(path[:t]+(a,a)+path[t:])
        for w in candidates:
            expected.append((s,len(path))); payload.append(' '.join(map(str,[4,i,len(w),*w])))
    proc=subprocess.run(['/tmp/consequence-windows','--retime-server'],input='\n'.join(payload)+'\n',text=True,capture_output=True,check=True)
    lines=iter(proc.stdout.splitlines());assert next(lines)=='READY'
    for (target,d),line in zip(expected,lines,strict=True):
        y=json.loads(line)['seq']; x=I
        for a in y:x=advance(x,a)
        assert x==target and len(y)==d
    (D/'sanity.json').write_text(json.dumps(dict(optimal_inputs=len(paths),inserted_detours=len(sample),tested=len(expected),seconds=time.monotonic()-start))+'\n')
if __name__=='__main__': main()
