from pathlib import Path
from fractions import Fraction as Q
import numpy as np,torch,sys,json,time
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
m=dt_net_recall_1d(64).double().eval();m.load_state_dict(torch.load(P.parent/'paper2_progressive_native_invariants_20261203/progressive.pth',map_location='cpu',weights_only=True))
layers=[m.projection[0],m.recur_block[0]]+[z for b in m.recur_block[2] for z in (b.conv1,b.conv2)]
mats=[];N=[]
for l in layers:
 w=l.weight.detach().numpy();f=[[sum(Q(float(v)) for v in r) for r in row] for row in w]
 p=max(x.denominator.bit_length()-1 for row in f for x in row)
 mats.append((np.array([[x.numerator<<(p-(x.denominator.bit_length()-1)) for x in row] for row in f],dtype=object),p))
 N.append(max(-((-sum(abs(x) for x in row).numerator)//sum(abs(x) for x in row).denominator) for row in f))
L=N[1]*(N[2]*N[3]+1)*(N[4]*N[5]+1);eta=((N[2]*N[3]+1)+N[3]+1)*(N[4]*N[5]+1)+N[5]+1
T=256;E=1
for _ in range(T):E=L*E+eta
p=E.bit_length()+100;S=1<<p;x=-S//2
def conv(k,h):
 W,s=mats[k];return (W@h)>>s
def relu(h):return np.maximum(h,0)
h=relu(conv(0,np.array([x],dtype=object)));E=1;rows=[];c=np.load(P.parent/'paper2_dt_window_20261203/bulk_center.npy').ravel();r=Q('1e-12')
for t in range(1,T+1):
 h=relu(conv(1,np.concatenate([h,[x]])));h=relu(conv(3,relu(conv(2,h)))+h);h=relu(conv(5,relu(conv(4,h)))+h)
 E=L*E+eta
 if t in (128,160,192,224,256):
  dist=max(abs(Q(int(v),S)-Q(float(q))) for v,q in zip(h,c));bound=dist+Q(E,S);rows.append(dict(t=t,distance=str(bound),approx=float(bound),passed=bound<=r));print(rows[-1]['approx'],t,rows[-1]['passed'],flush=True)
(P/'bulk_entry_grid.json').write_text(json.dumps(dict(rows=rows,L=L,eta=eta,p=p),indent=2)+'\n')
