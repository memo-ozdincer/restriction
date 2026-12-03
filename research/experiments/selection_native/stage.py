"""Recreate the precise translation unit and portable benchmark driver."""
from native import algebra_code,circuit_code
from pathlib import Path
import gzip,hashlib,json,sys
base=Path(__file__).resolve().parent
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
s=json.load(gzip.open(base/'native.json.gz'));lines=['#include <stdint.h>']
for r in s['records']:
    code=algebra_code(s['targets'][r['root']],r['method']=='cse') if r['path'] is None else circuit_code(r['path'])
    lines.append('void '+r['name']+'(const uint64_t *restrict x,uint64_t *restrict y){'+''.join(code)+'}')
src=out/'code.c';src.write_text('\n'.join(lines))
assert hashlib.sha256(src.read_bytes()).hexdigest()==s['source_sha256']
import ast
tree=ast.parse((base/'native.py').read_text())
timer=next(n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'uint64_t measure(fun f' in n.value)
(out/'timer.c').write_text(timer)
