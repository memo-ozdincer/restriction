"""Independent per-wire partner encoding, no dependency-cone assumptions, certified UNSAT."""
import gzip,hashlib,itertools,json,os,subprocess,tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import get_context
from pysat.card import CardEnc,EncType
from pysat.formula import CNF,IDPool
from pysat.solvers import Solver
from rank_census import here,setup

def design(core,rank,cap,ban,xs):
    p=IDPool(); cnf=CNF(); graph=[]; charged=[]
    for level,layer in enumerate(core):
        lift=lambda i:i+int(i>=rank)
        pairs=[(lift(i),lift(j)) for i,j in layer]
        fixed={i:j for a,b in pairs for i,j in [(a,b),(b,a)]}
        idle=sorted(set(range(28))-fixed.keys())
        opts={i: {j:p.id() for j in idle} for i in idle}
        for i,partners in opts.items():
            vals=list(partners.values());cnf.append(vals)
            for a,b in itertools.combinations(vals,2):cnf.append([-a,-b])
            for j,v in partners.items():
                if j<=i:continue
                other=opts[j][i]
                cnf.extend([[-v,other],[v,-other]])
                charged.append(v)
                if ban and level==ban[0] and (i,j)==tuple(map(lift,ban[1])):
                    cnf.append([-v])
        graph.append((fixed,opts))
    cnf.extend(CardEnc.atmost(charged,bound=cap,vpool=p,encoding=EncType.totalizer).clauses)
    for x in xs:
        wires=[p.id() for _ in range(28)]
        for i,v in enumerate(wires):cnf.append([v if x>>i&1 else -v])
        for fixed,opts in graph:
            out=[p.id() for _ in range(28)]
            for i in range(28):
                partners={fixed[i]:None} if i in fixed else opts[i]
                for j,sel in partners.items():
                    guard=[] if sel is None else [-sel]
                    if i==j:
                        cnf.extend([guard+[-wires[i],out[i]],guard+[wires[i],-out[i]]])
                    else:
                        for a,b in itertools.product([0,1],repeat=2):
                            v=min(a,b) if i<j else max(a,b)
                            cnf.append(guard+[wires[i] if a==0 else -wires[i], wires[j] if b==0 else -wires[j],out[i] if v else -out[i]])
            wires=out
        for i,v in enumerate(wires):cnf.append([v if i>=28-x.bit_count() else -v])
    return cnf

def check(args):
    core,ban=setup()
    rank,cap,forbid,xs=args
    cnf=design(core,rank,cap,ban if forbid else None, xs)
    with Solver(name='glucose4',bootstrap_with=cnf.clauses,with_proof=True) as s:
        ok=s.solve()
        if ok:return dict(rank=rank,cap=cap,verified=False)
        proof='\n'.join(s.get_proof())+'\n'
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder); cnf.to_file(root/'x.cnf');(root/'x.drat').write_text(proof)
        result=subprocess.run([os.getenv('DRAT_TRIM','/tmp/moonshot-drat-trim/drat-trim'),'x.cnf','x.drat'],cwd=root,capture_output=True,check=True)
        assert b's VERIFIED' in result.stdout
        if rank==0:
            for name in ['x.cnf','x.drat']:
                (here/f'rank0-cap{cap}-{name}.gz').write_bytes(gzip.compress((root/name).read_bytes(),mtime=0))
        return dict(rank=rank,cap=cap,forbid=forbid,rows=len(xs),cnf_sha256=hashlib.sha256((root/'x.cnf').read_bytes()).hexdigest(),drat_sha256=hashlib.sha256(proof.encode()).hexdigest(),bytes=len(proof),verified=True)

if __name__=='__main__':
    first=json.loads((here/'augment.json').read_text())
    second=json.loads((here/'forbidden.json').read_text())
    jobs=[]
    for a,b in zip(first,second):
        assert a['rank']==b['rank']
        xs=a['seed_inputs']+[h['input'] for h in a['history']]
        jobs.extend([(a['rank'],6,False,xs),(b['rank'],7,True,xs+[h['x'] for h in b['history']])])
    with ProcessPoolExecutor(4,mp_context=get_context('fork')) as ex:rows=list(ex.map(check,jobs))
    print('verified',sum(r['verified'] for r in rows),'of',len(rows))
    (here/'proofs.json').write_text(json.dumps(rows,indent=1)+'\n')
