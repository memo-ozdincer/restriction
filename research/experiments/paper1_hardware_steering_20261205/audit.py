import sys,json,gzip,hashlib,numpy as np
from pathlib import Path
P=Path(__file__).parent;E=P.parent
sys.path.insert(0,str(E/'paper1_hardware_pareto_20261205'))
from audit import independently_check
def main():
 roots={r['name']:np.array(r['x'],np.uint8) for r in json.load(gzip.open(E/'paper1_postcompile_prune_20261203/archive.json.gz','rt'))}
 d=json.load(gzip.open(P/'results.json.gz','rt'));count=0
 for r in d:
  n=r['width'];x=roots[r['name']]
  for m,v in r['arms'].items():
   b=v['best'];o=b['route'];assert independently_check(x,o['native'],n,'grid')==tuple(o['cost'][:2]);assert hashlib.sha256(np.asarray(o['native'],dtype='<u4').tobytes()).hexdigest()==o['native_hash'];count+=1
  assert independently_check(x,r['kms']['native'],n,'grid')==tuple(r['kms']['cost'][:2])
 print(count,'winner exact replays');(P/'audit.json').write_text(json.dumps(dict(roots=len(d),winner_replays=count,kms_replays=len(d))))
if __name__=='__main__':main()
