from pathlib import Path
import sys,json,hashlib
from fractions import Fraction as Q
import numpy as np,torch
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P.parent/'paper2_deep_thinking_w2_20261203'))
from vendor.dt_net_1d import dt_net_recall_1d
torch.set_num_threads(2);m=dt_net_recall_1d(64).double().eval();m.load_state_dict(torch.load(P/'progressive.pth',map_location='cpu',weights_only=True))
S=1<<54;L=1<<18;D=512
def norm(z):return Q(int(np.abs(z).sum(axis=1).max()),S)
def maxabs(z):return int(np.abs(z).max())
def prod(a,b):
 # Three base-L limbs; exact representable integer GEMMs, normalized carries.
 def limbs(z):return (z%L,(z//L)%L,z//(L*L))
 def dot(x,y):
  bound=int(np.abs(x).sum(1).max())*maxabs(y)
  assert bound<(1<<53)
  v=x.astype('float64')@y.astype('float64')
  assert np.array_equal(v,np.rint(v))
  out=v.astype('int64')
  for i,j in [(0,0),(len(x)-1,y.shape[1]-1),(len(x)//2,y.shape[1]//2)]:
   assert int(out[i,j])==sum(int(a)*int(b) for a,b in zip(x[i],y[:,j]))
  return out
 aa=limbs(a);bb=limbs(b);cs=[np.zeros((a.shape[0],b.shape[1]),dtype='int64') for _ in range(5)]
 for i in range(3):
  for j in range(3):cs[i+j]+=dot(aa[i],bb[j])
 for i in range(4):
  cs[i+1]+=cs[i]//L;cs[i]%=L
 remainder=cs[0]+cs[1]*L+cs[2]*L*L
 assert maxabs(cs[4])*L+maxabs(cs[3])+1 < (1<<62)
 return cs[3]+cs[4]*L+(remainder+S//2)//S
def mul(a,b):
 x,e=a;y,f=b
 z=prod(x,y)
 return z,e*norm(y)+norm(x)*f+e*f+Q(y.shape[1],2*S)
def add(a,b):return a[0]+b[0],a[1]+b[1]
def mask(a,sel):return a[0]*sel[:,None],a[1]
def n(a):return norm(a[0])+a[1]
def qmat(w):
 # Input is exact binary32 promoted to float64. Multiplication by power of two exact, nearest int <= 0.5/S.
 return np.rint(w*S).astype('int64'),Q(int((w!=0).sum(1).max()),2*S)
def convmat(conv,channels):
 x=torch.eye(8*channels,dtype=torch.float64).reshape(8*channels,channels,8)
 with torch.no_grad():return conv(x).reshape(8*channels,-1).numpy().T
raw=[convmat(m.recur_block[0],65)]
for b in m.recur_block[2]:raw.extend([convmat(b.conv1,64),convmat(b.conv2,64)])
M=[qmat(z) for z in raw];A0=qmat(raw[0][:,:D]);X0=qmat(raw[0][:,D:])
H=[qmat(convmat(m.head[0],64)),qmat(convmat(m.head[2],64)),qmat(convmat(m.head[4],32))]
d=np.load(P/'mask_witness.npz');rows=[]
for i,bits in enumerate(d['inputs']):
 x=torch.tensor(bits[None,None]-.5,dtype=torch.float64)
 with torch.inference_mode():
  h=m.projection(x)
  for _ in range(512):h=m.recur_block(torch.cat([h,x],1))
  c=np.rint(h.numpy().reshape(-1,1)*S).astype('int64')
  hh=torch.tensor(c.reshape(1,64,8)/S)
  z=m.recur_block[0](torch.cat([hh,x],1));prefs=[z.numpy().reshape(-1)];z=z.relu()
  for blk in m.recur_block[2]:
   a=blk.conv1(z);prefs.append(a.numpy().reshape(-1));q=blk.conv2(a.relu())+z;prefs.append(q.numpy().reshape(-1));z=q.relu()
 sels=[(p>0) for p in prefs];amb=np.abs(prefs[3])<1e-8;sels[3][amb]=False
 C=(c,Q(0));X=(np.rint((bits.reshape(-1,1)-.5)*S).astype('int64'),Q(0))
 # Fixed nominal map and preactivation derivatives, exact enclosures in induced infinity norm.
 pc=add(mul(A0,C),mul(X0,X));pa=A0;pre=[(pc,pa)];cv=mask(pc,sels[0]);av=mask(pa,sels[0])
 for k in [1,3]:
  p1=mul(M[k],cv);a1=mul(M[k],av);pre.append((p1,a1))
  p2=add(mul(M[k+1],mask(p1,sels[k])),cv);a2=add(mul(M[k+1],mask(a1,sels[k])),av);pre.append((p2,a2))
  cv=mask(p2,sels[k+1]);av=mask(a2,sels[k+1])
 A=av
 # Every nominal preactivation center +/- center evaluation norm error; ambiguous special bound.
 ampc,ampa=pre[3];amb_center=Q(maxabs(ampc[0][amb]),S)+ampc[1]
 amb_sens=norm(ampa[0][amb])+ampa[1]
 # Exact upper bound on columns' effect including quantization slack.
 amb_out=qmat(raw[4][:,amb]);amb_gain=n(amb_out)
 residual=norm(cv[0]-c)+cv[1]
 powers={0:(np.eye(D,dtype='int64')*S,Q(0)),1:A}
 def power(k):
  if k not in powers:
   a=k//2;powers[k]=mul(power(a),power(k-a))
  return powers[k]
 Ns=[n(power(k)) for k in range(33)]
 # Head interval around c using norm propagation and Lipschitz ReLU; exact center head check by interval.
 head= C
 for j,w in enumerate(H):
  head=mul(w,head)
  if j<2:
   head=(np.maximum(head[0],0),head[1])
 target=np.bitwise_xor.accumulate(bits.astype(int))
 headval=head[0].reshape(2,8);signed=(headval[1]-headval[0])*(2*target-1)
 headmargin=Q(int(signed.min()),S)-2*head[1]
 headgain=n(H[0])*n(H[1])*n(H[2])
 win=None; attempts=0
 for r in [Q(1,10**j) for j in range(12,4,-1)]:
  for q in [16,32,64,128]:
   R=q*r
   extra=amb_gain*(amb_center+amb_sens*R)
   ok=True;minmask=None
   for j,(pc,pa) in enumerate(pre):
    keep=~amb if j==3 else np.ones(len(sels[j]),bool)
    # Ensure selected and unselected nominal signs fixed throughout entire envelope.
    margin=Q(int(((pc[0].reshape(-1)*(2*sels[j].astype(int)-1))[keep]).min()),S)-pc[1]-n(pa)*R-(extra if j==4 else 0)
    minmask=margin if minmask is None else min(minmask,margin)
    ok&=margin>0
   if not ok or headmargin-2*headgain*R<=0:continue
   for eps in [Q('1e-10'),Q('1e-11'),Q(0)]:
    err=residual+extra+eps
    bounds=[Ns[t]*r+err*sum(Ns[:t],Q(0)) for t in range(1,33)]
    attempts+=1
    for k in [16,32]:
     if max(bounds[:k])<=R and bounds[k-1]<=r:
      win=dict(r=str(r),R=str(R),epsilon=str(eps),period=k,return_bound=str(bounds[k-1]),max_transient=str(max(bounds[:k])),mask_margin=str(minmask),head_margin=str(headmargin-2*headgain*R),one_step_residual=str(residual),ambiguous_error=str(extra));break
    if win:break
   if win:break
  if win:break
 row=dict(pattern=bits.astype(int).tolist(),ambiguous=int(amb.sum()),residual=float(residual),amb_sensitivity=float(amb_sens),amb_out_gain=float(amb_gain),power_norms=[float(x) for x in Ns],power_norms_exact=[str(x) for x in Ns],head_margin=float(headmargin),attempts=attempts,certificate=win,center_fixed=c.reshape(-1).tolist());rows.append(row);print(i,'residual',float(residual),'norm16/32',float(Ns[16]),float(Ns[32]),'win',win,flush=True)
(P/'local_proof_highprecision.json').write_text(json.dumps(dict(scope='fixed width8 four patterns, local periodic invariant, exact dyadic real arithmetic; no native entry',scale=S,rows=rows),indent=2)+'\n')
