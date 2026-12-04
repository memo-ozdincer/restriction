"""Independent replay of serialized certificates, no numerical proposals."""
from wave import *
from copy import deepcopy
from fractions import Fraction as Q
import hashlib

def check_wrong():
 r=json.load(open(P/'same_context.json'));q=json.load(open(P/'wave-2-10-1.json'));p,w=src(2,(1,0),1);assert hashfile(p)==r['source_sha']==q['source_sha'];W={k:dyadic(v) for k,v in w.items()};pre=tuple(tuple(Q(str(v)) for v in y) for y in q['B'][-1]);eps=Q('1e-5');H=16
 off=tuple(W['obs'][0][i]+W['bias'][i] for i in range(H))
 results=[]
 for z in r['proofs']:
  box=tuple(tuple(Q(v) for v in y) for y in z['box']);im=tuple(tuple(tanh_bound(v,bool(i))+(-eps if not i else eps) for v in row) for i,row in enumerate(shift(add(mul(box,W['self']),mul(pre,W['near'])),off)))
  assert contain(im,box)
  assert [[str(v) for v in y] for y in im]==z['image']
  sm=shift(mul(box,tuple((v,) for v in W['sum'])),(W['sum_b'][0],));ca=shift(mul(box,tuple((v,) for v in W['carry'])),(W['carry_b'][0],));assert sm[0][0]>0 or ca[1][0]<0
  assert str(sm[0][0])==z['sum_logits'][0][0] and str(ca[1][0])==z['carry_logits'][1][0]
  assert any(l>v or h<u for l,h,u,v in zip(box[0],box[1],pre[0],pre[1]))
  results.append(dict(index=z['index'],verified=True,sum=[float(sm[0][0]),float(sm[1][0])],carry=[float(ca[0][0]),float(ca[1][0])]))
 return results
out={}
for f in sorted(P.glob('wave-*.json')):
 r=json.load(open(f));s=r['stream'];a=r['tag'];c=r['carry'];
 if not r.get('proof',{}).get('proved'):continue
 z=verify(s,a,c,r);assert z==r['proof'];out[f.name]=z;print(f.name,'replayed',flush=True)
# Deliberate corruption: W excludes any nontrivial uncertainty.
r=json.load(open(P/'wave-2-10-1.json'));r['W'][0]=r['W'][1][:];z=verify(2,(1,0),1,r);assert not z['proved'];out['negative_control']=z;out['same_context']=check_wrong();(P/'replay.json').write_text(json.dumps(out,indent=2)+'\n')
print('all serialized checks and negative control passed',flush=True)
