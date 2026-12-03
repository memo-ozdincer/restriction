import os
os.environ['OPENBLAS_NUM_THREADS']='4';os.environ['VECLIB_MAXIMUM_THREADS']='4';os.environ['OMP_NUM_THREADS']='4'
import numpy as np,torch,hashlib,time,json,math
from pathlib import Path
from decimal import Decimal,getcontext,ROUND_CEILING
P=Path(__file__).resolve().parent;ROOT=P.parent.parent/'latent_pilot';N=1024;W=64
getcontext().prec=80;getcontext().rounding=ROUND_CEILING
D=Decimal;U=D(2)**-53;EPS=D('0.00001')
def dec(x):return D(float(x))
def gam(n):return n*U/(1-n*U)
def absmax(x):return float(np.max(np.abs(x)))
def exact_int_embed(w,b,x):
 # Common dyadic scale with exact int64 conversion. Verify products/sums and centered values fit int64 and representable in binary64.
 ratios=[float(z).as_integer_ratio() for z in np.r_[w.ravel(),b]];den=max(q for p,q in ratios);assert den&(den-1)==0
 k=den.bit_length()-1;ints=[p*(den//q) for p,q in ratios];ww=np.array(ints[:w.size],np.int64).reshape(w.shape);bb=np.array(ints[w.size:],np.int64)
 bound=max(sum(abs(int(v)) for v in row)+abs(int(y)) for row,y in zip(ww,bb));assert bound<2**53 and 128*bound<2**63
 e=x.astype(np.int64)@ww.T+bb;cent=64*e-e.sum(-1,keepdims=True);assert np.max(np.abs(cent))<2**53
 c=np.ldexp(cent.astype(np.float64),-k-6);assert np.all(np.isfinite(c))
 return c,dict(dyadic_den_exponent=k,integer_embed_abs_upper=bound,max_centered_integer=int(np.max(np.abs(cent))),centering_exact=True)
def layer(c,g,b,w,bias):
 # c is exact centered dyadic. Explicit average of squared values.
 v=np.mean(c*c,axis=-1,keepdims=True);den=np.sqrt(v+1e-5);raw=c/den;h=raw*g+b;q=h@w.T+bias
 stats=dict(cmax=absmax(c),vmin=float(v.min()),vmax=float(v.max()),dmin=float(den.min()),dmax=float(den.max()),rawmax=absmax(raw),hmax=absmax(h),qmax=absmax(q))
 return q,stats
def merge(a,b):
 if a is None:return b
 return {k:(min(a[k],b[k]) if k.endswith('min') else max(a[k],b[k])) for k in a}
def error_bound(st,g,b,w,bias):
 # Roundoff bound assuming exact c. var uses 64 products + at most64 sum/divide operations, conservative gamma_66.
 # All constants from exact stored float64 values, Decimal upward arithmetic; inflate observed maxima by 1+4u.
 inflate=1+4*U
 C=dec(st['cmax'])*inflate;V=dec(st['vmax'])*inflate;vmin=dec(st['vmin'])/inflate
 Evar=gam(66)*C*C
 # eps exact decimal; implementation float64 representability error ≤u*eps; addition rounding ≤u*|varCalc+epsCalc|/(1-u)
 Eadd=Evar+U*EPS+gam(1)*(V+EPS*(1+U))
 # real and implemented variance lower bound; sqrt sensitivity ≤1/(sqrt lower) (conservative factor vs true1/2)
 vlow=vmin-Evar+EPS;assert vlow>0
 # Decimal directed sqrt may use round-half-even; for lower denominator use observed dmin with separate conservative bound.
 smin=vlow.sqrt()*(1-D('1e-60'));Eden=Eadd/smin+gam(1)*dec(st['dmax'])*inflate
 dcalc=dec(st['dmin'])/inflate;dreal=dcalc-Eden;assert dreal>0
 Eraw=C*Eden/(dcalc*dreal)+gam(1)*dec(st['rawmax'])*inflate
 gmax=max(dec(abs(v)) for v in g);bmax=max(dec(abs(v)) for v in b)
 Eh=gmax*Eraw+gam(2)*(gmax*dec(st['rawmax'])*inflate+bmax)
 # Weight row-sums exact from Decimal representations, upward sum.
 W1=max(sum(dec(abs(x)) for x in row) for row in w);B=max(dec(abs(x)) for x in bias);H=dec(st['hmax'])*inflate
 Eq=W1*Eh+gam(65)*(W1*H+B)
 return dict(Evar=Evar,Eadd=Eadd,Eden=Eden,Eraw=Eraw,Eh=Eh,Eq=Eq,weight_abs_rowsum=W1,exact_cmax=C,real_denom_lower=dreal)
def main():
 torch.set_num_threads(1);out={};bits=(2*((np.arange(N)[:,None]>>np.arange(10))&1)-1).astype(np.int8);p32=np.load(P.parent/'head_census_raw.npz',allow_pickle=False)
 for name,head in [('static-key-42',1),('static-key-43',3)]:
  now=time.monotonic();ck=ROOT/name/'final.pt';raw=torch.load(ck,map_location='cpu',weights_only=True);w={k:v.detach().cpu().numpy().astype('d') for k,v in raw['model'].items()};assert all(np.isfinite(x).all() for x in w.values());slice0=slice(head*16,(head+1)*16)
  def get(which):
   embed='key' if which=='k' else 'e';norm='block.nk' if which=='k' else 'block.n1';return w[embed+'.weight'],w[embed+'.bias'],w[norm+'.weight'],w[norm+'.bias'],w['block.'+which+'.weight'][slice0],w['block.'+which+'.bias'][slice0]
  kw,kb,kg,knb,kp,kpb=get('k');kc,ke=exact_int_embed(kw,kb,bits);keys,ks=layer(kc,kg,knb,kp,kpb)
  qw,qb,qg,qnb,qp,qpb=get('q');qs=None;qe=None;best=math.inf;worst=None;bad=0;diff=0.;nseen=0;mins=np.empty(N*N,np.float64);competitors=np.empty(N*N,np.uint16)
  ref=p32[name+'-margin'][:,head]
  for start in range(0,N*N,2048):
   ix=np.arange(start,min(start+2048,N*N));i=ix//N;j=ix%N;x=np.concatenate((bits[i],bits[j]),1)
   c,es=exact_int_embed(qw,qb,x)
   if qe is None:qe=es
   else:qe['max_centered_integer']=max(qe['max_centered_integer'],es['max_centered_integer'])
   queries,s=layer(c,qg,qnb,qp,qpb);qs=merge(qs,s)
   z=queries@keys.T/4;row=np.arange(len(i));target=z[row,j].copy();z[row,j]=-np.inf;altid=z.argmax(-1);alt=z[row,altid];margin=target-alt
   mins[ix]=margin;competitors[ix]=altid;bad+=int((margin<=0).sum());nseen+=len(ix);diff=max(diff,float(np.max(np.abs(margin-ref[ix]))));t=int(margin.argmin())
   if margin[t]<best:best=float(margin[t]);worst=dict(row=int(i[t]),successor=int(j[t]),competitor=int(altid[t]),target_score=float(target[t]),competitor_score=float(alt[t]),margin=best,float32_margin=float(ref[ix[t]]))
   if start%(2048*128)==0:print(name,start,time.monotonic()-now,flush=True)
  assert nseen==N*N
  qerr=error_bound(qs,qg,qnb,qp,qpb);kerr=error_bound(ks,kg,knb,kp,kpb)
  Q=dec(qs['qmax'])*(1+4*U);K=dec(ks['qmax'])*(1+4*U);eq=qerr['Eq'];ek=kerr['Eq']
  # native score dot length16, division4 exact; error bound plus target−competitor subtraction.
  Escore=4*(eq*K+ek*Q+eq*ek)+gam(17)*4*Q*K
  Emargin=2*Escore+gam(1)*8*Q*K
  # Additional explicit 10× cushion for error-bound bookkeeping/rounding constants, not reliance on close margin.
  lower=dec(best)-10*Emargin
  row=dict(head=head,n_pairs=nseen,all_keys=N,nonpositive=bad,min_margin=best,worst=worst,max_float32_margin_diff=diff,key_stats=ks,query_stats=qs,key_exact_embedding=ke,query_exact_embedding=qe,key_errors={k:str(v) for k,v in kerr.items()},query_errors={k:str(v) for k,v in qerr.items()},score_error=str(Escore),margin_error=str(Emargin),conservative_real_margin_lower=str(lower),checkpoint_sha256=hashlib.sha256(ck.read_bytes()).hexdigest(),source_sha256=hashlib.sha256((ROOT/'run.py').read_bytes()).hexdigest(),seconds=time.monotonic()-now)
  out[name]=row;print(name,row,flush=True)
  np.savez_compressed(P/(name+'_margins64.npz'),margins=mins,competitors=competitors)
 (P/'result.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
