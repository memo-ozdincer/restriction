from pathlib import Path
import numpy as np,json
P=Path(__file__).resolve().parent
d=np.load(P/'windows.npz');v=d['states'];f=d['front']
T=np.arange(len(f))+128
# Conservative cone from right boundary, tested only windows causally isolated.
ok=f+51+5*T+1<4096
print('isolated states',sum(ok),T[ok][-1])
v=v[ok];f=f[ok]
rows=[]
for q in range(1,129):
 a=v[:-q,:,3:-3];best=np.full(len(a),np.inf);shift=np.zeros(len(a),int)
 for j in range(-3,4):
  e=np.max(abs(a-v[q:,:,3+j:98+j]),axis=(1,2))
  shift[e<best]=j;best=np.minimum(best,e)
 rows.append(dict(q=q,max=float(best.max()),median=float(np.median(best)),min=float(best.min()),last_half_max=float(best[len(best)//2:].max()),shifts={str(x):int(sum(shift==x)) for x in range(-3,4)}))
rows.sort(key=lambda x:x['last_half_max'])
(P/'registered_geometry.json').write_text(json.dumps(dict(isolated_count=len(v),last_tick=int(T[ok][-1]),results=rows),indent=2)+'\n')
print(rows[:8])
