from collections import deque
from functools import lru_cache
from pathlib import Path
import hashlib, heapq, json, sys, tarfile, time

HERE=Path(__file__).resolve().parent


def solve(rows, prefix=()):
    if any(not row for row in rows):return
    if len(prefix)==20:
        assert not rows
        yield prefix
        return
    for bit in (False, True):
        lit=(len(prefix)+1)*(1 if bit else -1)
        reduced=[tuple(x for x in row if x!=-lit) for row in rows if lit not in row]
        yield from solve(reduced,prefix+(bit,))


def verify(formula, row):
    clauses=[tuple(map(int,line.split()[:-1])) for line in formula.decode().splitlines() if len(line.split())==4 and line.split()[-1]=='0']
    assert len(clauses)==91 and all(len(c)==len(set(map(abs,c)))==3 for c in clauses)
    sols=list(solve(clauses));assert len(sols)==row['solutions']
    def bits(x):return tuple(c=='1' for c in f'{x:020b}'[::-1])
    def number(s):return int(''.join('1' if b else '0' for b in reversed(s)),2)
    @lru_cache(None)
    def false(s):
        return tuple(i for i,row in enumerate(clauses) if all(s[abs(lit)-1]!=(lit>0) for lit in row))
    def children(s,cap,focus):
        variables={abs(v)-1 for c in false(s) for v in clauses[c]}
        for i in range(len(s)):
            if focus and i not in variables:continue
            t=s[:i]+(not s[i],)+s[i+1:]
            if len(false(t))<=cap:
                yield t, int(i not in variables)
    initial=bits(row['witness']['1'][0]);nearest=min(sum(a!=b for a,b in zip(initial,s)) for s in sols)
    def search(cap,focus,minprep):
        best={initial:(0,0)};prev={};queue=[(0,0,initial)]
        while queue:
            cost,length,s=heapq.heappop(queue)
            if best[s]!=(cost,length):continue
            if not false(s):
                path=[s]
                while path[-1] in prev:path.append(prev[path[-1]])
                path.reverse()
                details=[]
                for a,b in zip(path,path[1:]):
                    v=next(i+1 for i,(x,y) in enumerate(zip(a,b)) if x!=y)
                    old=false(a); details.append(dict(state=number(a),false_clauses=[[i+1,*clauses[i]] for i in old],flip=v,focused=any(v in map(abs,clauses[i]) for i in old)))
                return dict(states_seen=len(best),length=length,target=number(s),path=details,prep=sum(not z['focused'] for z in details),target_hamming=sum(a!=b for a,b in zip(initial,s)))
            for t,prep in children(s,cap,focus):
                score=(cost+(prep if minprep else 0), length+1)
                if score<best.get(t,(999999,999999)):
                    best[t]=score;prev[t]=s;heapq.heappush(queue,(*score,t))
        return dict(states_seen=len(best),length=None)
    # Check the archived path independently using textual assignments.
    original=[bits(x) for x in row['witness']['1']];assert original[-1] in sols
    assert all(len(false(s))==1 and sum(a!=b for a,b in zip(s,t))==1 for s,t in zip(original,original[1:]))
    a,b,c,d=search(1,True,False),search(1,False,False),search(1,False,True),search(2,True,False)
    assert a['length'] is None and b['length']==len(original)-1 and c['prep']>=1
    # A shortest Hamming walk toggles each differing bit exactly once.
    @lru_cache(None)
    def peak_to(s, target):
        if s==target:return 0,()
        failed=false(s)
        if not failed:return 999,()
        available={abs(v)-1 for clause in failed for v in clauses[clause]}
        choices=[]
        for i in sorted(available):
            if s[i]==target[i]:continue
            t=s[:i]+(target[i],)+s[i+1:]
            future,path=peak_to(t,target)
            choices.append((max(len(failed),future),(i+1,)+path))
        return min(choices,default=(999,()))
    peak,flips,target=min((*peak_to(initial,s),number(s)) for s in sols if sum(a!=b for a,b in zip(initial,s))==nearest)
    assert len(flips)==nearest and peak<999
    return dict(instance=row['instance'],initial=number(initial),solutions=len(sols),nearest=nearest,focused_nearest_min_peak=peak,focused_nearest_flips=flips,focused_nearest_target=target,focused_cap1=a,free_shortest=b,free_min_prep=c,focused_cap2=d)

def main(archive):
    started=time.monotonic();panel=json.loads((HERE/'panel_13_32.json').read_text());out=[]
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==panel['archive_sha256']
    with tarfile.open(archive) as tar:
        for row in panel['rows']:
            if '1' in row['witness']:
                raw=tar.extractfile(row['instance']).read();assert hashlib.sha256(raw).hexdigest()==row['sha256'];out.append(verify(raw,row))
    (HERE/'independent.json').write_text(json.dumps(dict(seconds=time.monotonic()-started,rows=out),indent=2)+'\n')
if __name__=='__main__':main(Path(sys.argv[1]))
