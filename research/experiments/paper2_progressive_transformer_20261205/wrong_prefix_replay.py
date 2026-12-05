"""Replay serialized proof at 256-bit product /4096-bit entry precision; no center synthesis."""
import sys,json,hashlib,copy
from pathlib import Path
from wrong_prefix import raw,verify,arb
p=json.loads(Path(sys.argv[2]).read_text())
assert hashlib.sha256(raw).hexdigest()==p['model_sha256']
proof=next(a for a in p['proofs'] if 'verified' in a)
result=verify(proof['word'],proof,arb('1e-10'))
bad=copy.deepcopy(proof);bad['k']=1
try:
    verify(bad['word'],bad,arb(0))
except ArithmeticError:
    result['negative_control']='invalid K=1 rejected'
else:
    raise AssertionError('invalid period one accepted')
Path('wrong-prefix-replay.json').write_text(json.dumps(result,indent=2))
print('exact certificate replayed, wrong_sites=',result['wrong_sites'], 'entry=',result['entry_tick'], 'control=',result['negative_control'])
