from subprocess import run
import json,sys,time
from xor_external import random_rows

for seed in (0,1):
    direct = random_rows(10,.4,seed)
    for transpose in (False,True):
        rows = ([sum(((v>>i)&1)<<j for j,v in enumerate(direct)) for i in range(10)]
                if transpose else direct)
        for extra in range(4,7):
            query = f'10 {extra} 15000000 '+' '.join(map(str,rows))+'\n'
            start = time.monotonic()
            result = run([sys.argv[1],'filter'],input=query,text=True,check=True,capture_output=True).stdout.split()
            if result[0]=='SAT':
                have = {1<<i for i in range(10)}
                for op in result[2:]:
                    a,b,c = map(int,op.split(','))
                    assert a in have and b in have and a^b==c
                    have.add(c)
                assert set(rows)<=have
            print(json.dumps(dict(seed=seed,transposed=transpose,rows=rows,extra=extra,
                                  status=result[0],nodes=int(result[1]),seconds=time.monotonic()-start,
                                  witness=result[2:])),flush=True)
            if result[0]!='UNSAT': break
