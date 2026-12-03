import sys,struct,time,numpy as np
from scipy.optimize import linear_sum_assignment
f=sys.stdin.buffer;g=sys.stdout.buffer
while True:
 a=f.read(4)
 if not a:break
 n=struct.unpack('<I',a)[0]
 if n==0:break
 b=f.read(n*n*4);assert len(b)==n*n*4
 x=np.frombuffer(b,dtype='<f4').reshape(n,n)
 t=time.perf_counter();r,c=linear_sum_assignment(x,maximize=True);dt=time.perf_counter()-t
 assert np.array_equal(r,np.arange(n));g.write(c.astype('<i4').tobytes()+struct.pack('<d',dt));g.flush()
