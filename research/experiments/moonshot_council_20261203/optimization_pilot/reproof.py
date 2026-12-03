from pathlib import Path
from pysat.formula import CNF
from pysat.solvers import Solver
import sys,time,json
root=Path(sys.argv[1]);now=time.monotonic();c=CNF(from_file=str(root/'terminal.cnf'))
s=Solver(name='glucose4',bootstrap_with=c.clauses,with_proof=True);s.conf_budget(100000);r=s.solve_limited(expect_interrupt=True);assert r is False
p=s.get_proof();(root/'fresh-glucose.drat').write_text('\n'.join(p)+'\n');(root/'reproof.json').write_text(json.dumps(dict(result=r,proof_lines=len(p),elapsed=time.monotonic()-now,stats=s.accum_stats()),indent=2))
