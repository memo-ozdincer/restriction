import os
os.environ['OPENBLAS_NUM_THREADS']='4';os.environ['VECLIB_MAXIMUM_THREADS']='4';os.environ['OMP_NUM_THREADS']='4'
import numpy as np, torch, math,json,hashlib,time
from fractions import Fraction
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent/'latent_pilot';N=1024;S=1<<20;MAX=2**63-1
def ceildiv(a,b):return -((-a)//b)
def absmax(x):return int(np.max(np.abs(x)))
def quant(w):
 shape=w.shape;lo=[];hi=[]
 for z in w.ravel():
  a,b=float(z).as_integer_ratio();lo.append(a*S//b);hi.append(-((-a*S)//b))
 return np.array(lo,np.int64).reshape(shape),np.array(hi,np.int64).reshape(shape)
def exact_center_interval(w,b,x):
 rs=[float(z).as_integer_ratio() for z in np.r_[w.ravel(),b]];den=max(q for p,q in rs);assert den&(den-1)==0
 vals=[p*(den//q) for p,q in rs];ww=np.array(vals[:w.size],np.int64).reshape(w.shape);bb=np.array(vals[w.size:],np.int64)
 bound=max(sum(abs(int(v)) for v in row)+abs(int(y)) for row,y in zip(ww,bb));assert 128*bound<MAX
 e=x.astype(np.int64)@ww.T+bb;center=64*e-e.sum(-1,keepdims=True);den*=64;assert den>=S and den%S==0
 ds=den//S;cl=center//ds;ch=ceildiv(center,ds);return cl,ch
def sqrt_interval(lo,hi):
 amin=np.where((lo<=0)&(hi>=0),0,np.minimum(np.abs(lo),np.abs(hi)));amax=np.maximum(np.abs(lo),np.abs(hi));assert 64*absmax(amax)**2<MAX
 vl=(amin*amin).sum(-1,keepdims=True)//64+S*S//100000;vh=ceildiv((amax*amax).sum(-1,keepdims=True),64)+ceildiv(S*S,100000)
 assert vl.min()>0
 dl=np.array([math.isqrt(int(x)) for x in vl.ravel()],np.int64).reshape(vl.shape);dh=np.array([math.isqrt(int(x)) for x in vh.ravel()],np.int64).reshape(vh.shape);dh+=dh*dh<vh
 assert np.all(dl*dl<=vl) and np.all((dl+1)**2>vl) and np.all(dh*dh>=vh) and np.all((dh-1)**2<vh)
 return dl,dh
def layer(cl,ch,g,b,w,bias):
 dl,dh=sqrt_interval(cl,ch);assert absmax(cl)*S<MAX and absmax(ch)*S<MAX
 rl=(cl*S)//np.where(cl>=0,dh,dl);rh=ceildiv(ch*S,np.where(ch>=0,dl,dh));assert np.all(rl<=rh)
 gl,gh=quant(g);bl,bh=quant(b);assert max(absmax(rl),absmax(rh))*max(absmax(gl),absmax(gh))<MAX
 cs=np.stack([rl*gl,rl*gh,rh*gl,rh*gh]);hl=cs.min(0)//S+bl;hh=ceildiv(cs.max(0),S)+bh;assert np.all(hl<=hh)
 wl,wh=quant(w);bpl,bph=quant(bias);dx=hh-hl;dw=wh-wl
 # Use exact integer dot and conservative uniform abs error about lower endpoints.
 dot_bound=64*absmax(hl)*absmax(wl);err_bound=64*(absmax(hl)*absmax(dw)+absmax(dx)*absmax(wl)+absmax(dx)*absmax(dw));assert dot_bound+err_bound<MAX
 prod=hl@wl.T;err=np.abs(hl)@dw.T+dx@np.abs(wl).T+dx@dw.T
 ql=(prod-err)//S+bpl;qh=ceildiv(prod+err,S)+bph;assert np.all(ql<=qh)
 return ql,qh,dict(lower_denom=int(dl.min()),upper_denom=int(dh.max()),max_center_width=absmax(ch-cl),max_norm_width=absmax(rh-rl),max_affine_width=absmax(dx),max_projection_width=absmax(qh-ql))
def get(w,which,head):
 e='key' if which=='k' else 'e';n='block.nk' if which=='k' else 'block.n1';sl=slice(head*16,(head+1)*16);return w[e+'.weight'],w[e+'.bias'],w[n+'.weight'],w[n+'.bias'],w['block.'+which+'.weight'][sl],w['block.'+which+'.bias'][sl]
def make(args,x):
 ew,eb,ng,nb,pw,pb=args;cl,ch=exact_center_interval(ew,eb,x);return layer(cl,ch,ng,nb,pw,pb)
if __name__=='__main__':
 torch.set_num_threads(1);bits=(2*((np.arange(N)[:,None]>>np.arange(10))&1)-1).astype(np.int8);out={}
 for name,head in [('static-key-42',1),('static-key-43',3)]:
  now=time.monotonic();raw=torch.load(ROOT/name/'final.pt',map_location='cpu',weights_only=True);w={k:v.detach().cpu().numpy().astype('d') for k,v in raw['model'].items()};kl,kh,ks=make(get(w,'k',head),bits);ka=absmax(kl);kd=absmax(kh-kl);best=2**63-1;worst=None;qmax=qd=0;checked=0;qs=None
  for start in range(0,N*N,2048):
   ix=np.arange(start,min(start+2048,N*N));i=ix//N;j=ix%N;ql,qh,s=make(get(w,'q',head),np.concatenate((bits[i],bits[j]),1));qmax=max(qmax,absmax(ql));qd=max(qd,absmax(qh-ql));qs=s if qs is None else {k:(min(qs[k],s[k]) if k=='lower_denom' else max(qs[k],s[k])) for k in qs}
   # Dot products and differences EXACT: any absolute partial sum <2^52,
   # factors and intermediate products integers exactly representable, no rounding.
   assert 16*absmax(ql)*ka<2**52
   z=ql.astype('d')@kl.astype('d').T
   assert np.all(z==np.floor(z));z=z.astype(np.int64)
   for t in (0,len(ix)//2,len(ix)-1):
    assert np.array_equal(z[t],ql[t]@kl.T);checked+=N
   t=z[np.arange(len(ix)),j].copy();z[np.arange(len(ix)),j]=-(1<<62);competitor=z.argmax(1);v=z[np.arange(len(ix)),competitor];gap=t-v;b=int(gap.argmin())
   if gap[b]<best:best=int(gap[b]);worst=dict(row=int(i[b]),succ=int(j[b]),competitor=int(competitor[b]),integer_center_gap=best)
  rad=16*(qmax*kd+ka*qd+qd*kd);num=best-2*rad;den=4*S*S;assert num>0,(best,rad)
  row=dict(head=head,n_pairs=N*N,keys=N,integer_dot_sample_checks=checked,fixed_scale=S,key_stats=ks,query_stats=qs,key_abs_bound=ka,query_abs_bound=qmax,key_width=kd,query_width=qd,dot_abs_bound=16*qmax*ka,integer_min_gap=best,worst=worst,global_dot_error_radius=rad,exact_rational_margin_lower=[num,den],lower_decimal=float(Fraction(num,den)),seconds=time.monotonic()-now)
  print(name,row,flush=True);out[name]=row
 (P/'fixedpoint.json').write_text(json.dumps(out,indent=2))
