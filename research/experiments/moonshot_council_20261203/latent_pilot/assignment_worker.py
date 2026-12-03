"""External SciPy CPU solver, never receives labels."""
import sys,struct,time,numpy as np,scipy
from scipy.optimize import linear_sum_assignment
N=1024;SIZE=4*N*N
print(scipy.__version__,flush=True)
def readexact(n):
 b=sys.stdin.buffer.read(n)
 if not b:return None
 assert len(b)==n
 return b
while True:
 b=readexact(SIZE)
 if b is None:break
 a=np.frombuffer(b,dtype='<f4').reshape(N,N)
 start=time.perf_counter();rows,cols=linear_sum_assignment(a,maximize=True);elapsed=time.perf_counter()-start
 assert np.array_equal(rows,np.arange(N)) and len(np.unique(cols))==N
 sys.stdout.buffer.write(cols.astype('<i4').tobytes()+struct.pack('<d',elapsed));sys.stdout.buffer.flush()
