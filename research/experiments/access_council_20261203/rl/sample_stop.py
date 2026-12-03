from pathlib import Path
import ctypes as C
import numpy as np
P=Path(__file__).resolve().parent
lib=C.CDLL(str(P/'sampler_stop.so'))
cp=C.c_void_p
lib.sampler_stop.argtypes=[cp,cp,cp,C.c_int,C.c_int,C.c_int,C.c_double,C.c_int,cp,cp,cp,cp,cp]
lib.sampler_stop.restype=C.c_int
def run(logits,u,y,mode,temp=1):
 z=np.ascontiguousarray(logits,dtype=np.float64);u=np.ascontiguousarray(u,dtype=np.float64);y=np.ascontiguousarray(y,dtype=np.int64)
 B,G,n=u.shape
 a=np.full((B,G,n),-1,np.int64);r=np.zeros((B,G),np.uint8);q=np.full((B,G),np.nan,np.float64);c=np.empty(4,np.int64);length=np.empty(B,np.int64);ptr=lambda x:x.ctypes.data_as(C.c_void_p)
 code=lib.sampler_stop(ptr(z),ptr(u),ptr(y),B,G,n,temp,mode,ptr(a),ptr(r),ptr(q),ptr(length),ptr(c));assert code==0,code
 active=np.arange(G)[None]<length[:,None];assert np.array_equal(active,a[:,:,0]>=0);assert np.array_equal(r,(a==y[:,None]).all(2));assert (r.sum(1)<=1).all();assert (r.sum(1)==1).all() or (length[r.sum(1)==0]==G).all();assert c[3]==length.sum() and c[1]==n*c[3]
 return a,r,q,length,c
