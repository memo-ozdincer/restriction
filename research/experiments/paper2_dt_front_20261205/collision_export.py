from pathlib import Path
import numpy as np,torch,sys,json,hashlib
from fractions import Fraction as Q
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
m=dt_net_recall_1d(64).eval();m.load_state_dict(torch.load(P.parent/'paper2_progressive_native_invariants_20261203/progressive.pth',map_location='cpu',weights_only=True))
conv=[m.projection[0],m.recur_block[0]]+[z for b in m.recur_block[2] for z in (b.conv1,b.conv2)]+[m.head[i] for i in (0,2,4)]
lines=[];norms=[]
for layer in conv:
 w=layer.weight.detach().numpy();q=[Q(float(v)) for v in w.ravel()];ex=max(x.denominator.bit_length()-1 for x in q);vals=[int(x*(1<<ex)) for x in q];assert all(Q(v,1<<ex)==x for v,x in zip(vals,q))
 norms.append(max(sum(abs(x) for x in q[i*w.shape[1]*3:(i+1)*w.shape[1]*3]) for i in range(w.shape[0])))
 lines.append(' '.join(map(str,[*w.shape,ex])));lines.append(' '.join(map(str,vals)))
L=[(v.numerator+v.denominator-1)//v.denominator for v in norms];A=L[1]*(1+L[2]*L[3])*(1+L[4]*L[5]);B=(1+L[2]*L[3]+L[3]+1)*(1+L[4]*L[5])+L[5]+1
HL=L[6]*L[7]*L[8];HE=L[7]*L[8]+L[8]+1
T=int(sys.argv[1]);E=1
for _ in range(T):E=A*E+B
prec=max(128,(HL*E+HE).bit_length()+100); N=161
d=np.load(P.parent/'paper2_dt_window_20261203/tiled_center.npy').reshape(N,64).T;vals=[Q(float(v))*(1<<prec) for v in d.ravel()];assert all(v.denominator==1 for v in vals)
lines=[' '.join(map(str,[prec,T,N]))]+lines+[' '.join(map(str,[1,A,B,HL,HE])),' '.join(str(int(v)) for v in vals)]
(P/'collision_input.txt').write_text('\n'.join(lines)+'\n')
(P/'collision_metadata.json').write_text(json.dumps(dict(precision=prec,T=T,N=N,norms_exact=[str(x) for x in norms],upper_norms=L,lipschitz=A,round_units=B,head_L=HL,head_eta=HE,error_final=str(HL*E+HE),input_sha256=hashlib.sha256((P/'collision_input.txt').read_bytes()).hexdigest()),indent=2)+'\n')
print('precision',prec,'L',A,'round unit',B,'N',N)
