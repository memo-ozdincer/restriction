from pathlib import Path
import numpy as np,json
P=Path(__file__).resolve().parent;rows=[]
for W,t in [(8,128),(128,512),(512,768)]:
 d=np.load(P/f'states{W}.npz');b=d['bits'].astype(int);h=d[str(t)];par=np.bitwise_xor.accumulate(b,axis=1)
 for k in range(5):
  boxes={}
  for i in range(len(b)):
   for j in range(W):
    # Padding has distinct symbol; prefix parity at left edge of local context anchors semantics.
    l=j-k;key=(int(par[i,l-1]) if l>0 else 0,)+tuple(int(b[i,x]) if 0<=x<W else 2 for x in range(l,j+k+1))
    z=h[i,j];v=boxes.get(key)
    if v is None:boxes[key]=[z.copy(),z.copy(),1]
    else:v[0]=np.minimum(v[0],z);v[1]=np.maximum(v[1],z);v[2]+=1
  widths=[float((hi-lo).max()) for lo,hi,n in boxes.values() if n>1]
  row=dict(width=W,context_radius=k,contexts=len(boxes),multiple=len(widths),max_class_span=max(widths,default=0),median_class_span=float(np.median(widths)) if widths else 0,all_samples=len(b)*W)
  rows.append(row);print(row)
(P/'context.json').write_text(json.dumps(rows,indent=2)+'\n')
