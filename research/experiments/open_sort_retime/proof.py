"""Rebuild each broad retiming exclusion as a standalone CNF and check a DRAT proof."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pysat.formula import CNF
from pysat.solvers import Solver
import retime
from retime import HERE,Retime,target

def prove(row):
    class FormulaSink(CNF):
        add_clause = CNF.append
        append_formula = CNF.extend
    clauses=FormulaSink()
    enc=Retime(28,target(row['full']),row['rank'],row['cap'],directional=True,sink=clauses)
    for x in row['seed_rows']+[r['input'] for r in row['raw']]:enc.observe(x)
    with Solver(name='glucose4',bootstrap_with=clauses,with_proof=True) as solver:
        assert solver.solve() is False
        drat=solver.get_proof()
    with tempfile.TemporaryDirectory() as tmp:
        cnf=Path(tmp)/'case.cnf'
        proof=Path(tmp)/'case.drat'
        clauses.to_file(cnf)
        proof.write_text('\n'.join(drat)+'\n')
        tool=os.environ.get('DRAT_TRIM','drat-trim')
        verified=subprocess.run([tool,str(cnf),str(proof)],capture_output=True,text=True)
        assert 's VERIFIED' in verified.stdout,(verified.stdout,verified.stderr,drat[:2])
        digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
        return dict(rank=row['rank'],full=row['full'],cap=row['cap'],
                    cnf_sha256=digest(cnf),proof_sha256=digest(proof),
                    clauses=len(clauses.clauses),proof_lines=len(drat),verified=True)
if __name__=='__main__':
    rows=json.loads(gzip.decompress((HERE/'broad.json.gz').read_bytes()))
    with ProcessPoolExecutor(3) as workers:
        out=list(workers.map(prove,[r for r in rows if r['directional']]))
    assert len(out)==56
    (HERE/'proofs.json').write_text(json.dumps(out,indent=1)+'\n')
    print('verified',len(out))
