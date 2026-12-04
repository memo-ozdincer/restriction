from pathlib import Path
import sys,torch,numpy as np,json,hashlib
from fractions import Fraction as Q
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
m=dt_net_recall_1d(64).eval();m.load_state_dict(torch.load(P/'progressive.pth',map_location='cpu',weights_only=True))
conv=[m.projection[0],m.recur_block[0]]
for b in m.recur_block[2]:conv.extend([b.conv1,b.conv2])
lines=[];norms=[]
for layer in conv:
 w=layer.weight.detach().numpy();q=[Q(float(v)) for v in w.ravel()];ex=max(x.denominator.bit_length()-1 for x in q);vals=[int(x*(1<<ex)) for x in q];assert all(Q(v,1<<ex)==x for v,x in zip(vals,q))
 norms.append(max((sum(abs(x) for x in q[i*w.shape[1]*3:(i+1)*w.shape[1]*3]) for i in range(w.shape[0]))))
 lines.append(' '.join(map(str,[*w.shape,ex])));lines.append(' '.join(map(str,vals)))
L=[(v.numerator+v.denominator-1)//v.denominator for v in norms];A=L[1]*(1+L[2]*L[3])*(1+L[4]*L[5]);B=(1+L[2]*L[3]+L[3]+1)*(1+L[4]*L[5])+L[5]+1
E=1
for _ in range(128):E=A*E+B
prec=max(128,E.bit_length()+100)
p=json.load(open(P/'local_proof_highprecision.json'))
lines=[' '.join(map(str,[prec,128,len(p['rows'])]))]+lines
for r in p['rows']:
 lines.append(' '.join(map(str,r['pattern'])));lines.append(' '.join(map(str,r['center_fixed'])))
 rr=Q(r['certificate']['r']);lines.append(f'{rr.numerator} {rr.denominator}')
lines.append(str(E))
(P/'entry_input.txt').write_text('\n'.join(lines)+'\n')
(P/'entry_metadata.json').write_text(json.dumps(dict(precision=prec,norms_exact=[str(x) for x in norms],upper_norms=L,lipschitz=A,round_units=B,error_N128=str(E),input_sha256=hashlib.sha256((P/'entry_input.txt').read_bytes()).hexdigest()),indent=2)+'\n')
print('precision',prec,'L',A,'round unit',B)
