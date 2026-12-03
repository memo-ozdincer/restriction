from pathlib import Path
import ctypes as C
import numpy as np
P=Path(__file__).resolve().parent
lib=C.CDLL(str(P/'sampler.so'))
cp=C.c_void_p
lib.sampler.argtypes=[cp,cp,cp,C.c_int,C.c_int,C.c_int,C.c_double,C.c_int,cp,cp,cp,cp,cp]
lib.sampler.restype=C.c_int
def run(logits,u,y,mode,temp=1):
 z=np.ascontiguousarray(logits,dtype=np.float64);u=np.ascontiguousarray(u,dtype=np.float64);y=np.ascontiguousarray(y,dtype=np.int64)
 B,G,n=u.shape;assert z.shape==(B,n,n) and y.shape==(B,n)
 ac=np.empty((B,G,n),np.int64);m=np.empty((B,G,n,n),np.float64);r=np.empty((B,G),np.uint8);q=np.empty((B,G),np.float64);count=np.empty(3,np.int64)
 ptr=lambda a:a.ctypes.data_as(C.c_void_p)
 ret=lib.sampler(ptr(z),ptr(u),ptr(y),B,G,n,temp,mode,ptr(ac),ptr(m),ptr(r),ptr(q),ptr(count));assert ret==0,ret
 assert np.array_equal(r,(ac==y[:,None]).all(-1))
 return ac,m,r,q,count
