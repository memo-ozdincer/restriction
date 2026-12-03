import sys,json,itertools,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent))
from census import b,load,aut,legal,key
for top in ('L','T'):
 n=6;w,m=load(n,top);A=legal(n,top);F=[(k,p) for k in range(4) for p in aut(n,A)]
 gold=[np.load(f,allow_pickle=False).astype(np.uint8).tolist() for f in sorted((b.R/'Gold Matrices/Card_6').glob('*.npy'))];assert len(gold)==100
 np.savez_compressed(f'/tmp/access-gold6{top}-weights.npz',**{f'{k}/{z}':v for k,aa in w.items() for z,v in aa.items()})
 (P/f'{top}_inputs.json').write_text(json.dumps(dict(meta=m,top=top,actions=A,frames=F,gold=gold),indent=2))
 print(top,len(F),m['sha256'])
