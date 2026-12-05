import numpy as np,json
from pathlib import Path
P=Path(__file__).parent;E=P.parent;rows=[]
for m in ('ordinary','progressive','published'):
 d=np.load(E/'frontier_dt_premise_change_20261203/results'/m/'raw.npz')
 for W in (128,512):
  if f'w{W}_ids' not in d:continue
  for j in (W//8,W//2,W*7//8):
   e=d[f'w{W}_j{j}_a{W}_carry_errors'];tr=np.all(e[:,:17,j:],axis=(1,2))
   if m=='progressive':
    new=np.load(P/'panel_raw.npz')[f'w{W}_j{j}_trigger'];base=np.load(P/'panel_raw.npz')[f'w{W}_j{j}_raw'];tr2=np.load(P/'panel_raw.npz')[f'w{W}_j{j}_trigger_trigger']; assert np.array_equal(tr,tr2);assert np.array_equal(base[:,-1],e[:,-1])
    assert np.array_equal(base[~tr],new[~tr])
   else:
    assert not any(tr);new=e
   assert not new[:,:,:j].any()
   rows.append(dict(model=m,width=W,j=j,n=len(e),trigger=int(tr.sum()),old=int((~e[:,-1].any(1)).sum()),replayed_or_reused=int((~new[:,-1].any(1)).sum())))
print(rows);a={k:sum(r[k] for r in rows) for k in ('n','trigger','old','replayed_or_reused')};assert a==dict(n=192,trigger=1,old=191,replayed_or_reused=192);(P/'audit.json').write_text(json.dumps(dict(rows=rows,total=a),indent=2));print(a)
