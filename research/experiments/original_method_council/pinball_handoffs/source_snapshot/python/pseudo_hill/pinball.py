"""Pinball hard geometry with an explicitly specified deterministic local engine."""
from __future__ import annotations
import ctypes
from dataclasses import asdict,dataclass
import hashlib,json,subprocess,sys
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[2]

@dataclass(frozen=True)
class Physics:
    force:float=.003
    speed:float=.03
    drag:float=.995
    horizon:int=600
    correction_cap:float=.2

class Course:
    def __init__(self,filename=None,physics=None):
        self.path=Path(filename) if filename else ROOT/'courses/pinball-hard/course.json'
        self.data=json.loads(self.path.read_text());self.c=physics or Physics()
        self.start=np.array(self.data['start']);self.goal=np.array(self.data['goal'][:2])
        self.goal_radius=self.data['goal'][2];self.radius=self.data['radius']
        self.vertices=np.ascontiguousarray([v for polygon in self.data['polygons'] for v in polygon],dtype=np.float64)
        self.offsets=np.ascontiguousarray(np.r_[0,np.cumsum([len(p) for p in self.data['polygons']])],dtype=np.int32)
        source=Path(__file__).with_name('pinball_native.cpp')
        digest=hashlib.sha256(source.read_bytes()).hexdigest()[:12]
        directory=ROOT/'.native';directory.mkdir(exist_ok=True)
        library=directory/f'pinball-{digest}{".dylib" if sys.platform=="darwin" else ".so"}'
        if not library.exists():
            subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(source),'-o',str(library)],check=True)
        self.lib=ctypes.CDLL(str(library));d=ctypes.POINTER(ctypes.c_double);n=ctypes.POINTER(ctypes.c_int)
        self.lib.pinball_valid.argtypes=[ctypes.c_double]*3+[d,n,ctypes.c_int];self.lib.pinball_valid.restype=ctypes.c_int
        self.lib.pinball_step.argtypes=[ctypes.c_int,d,d,d,d,n,d,n,ctypes.c_int]+[ctypes.c_double]*5
        self.lib.pinball_step.restype=None
        self._v=self.vertices.ctypes.data_as(d);self._o=self.offsets.ctypes.data_as(n);self._d=d;self._n=n

    def valid(self,positions):
        return np.array([bool(self.lib.pinball_valid(float(p[0]),float(p[1]),self.radius,
            self._v,self._o,len(self.offsets)-1)) for p in np.atleast_2d(positions)])

    def initial(self,n=1,budgets=(0.,0.)):
        s=np.zeros((n,7));s[:,:2]=self.start;s[:,5:]=budgets;return s

    def success(self,s):
        s=np.atleast_2d(s)
        return (np.linalg.norm(s[:,:2]-self.goal,axis=1)<self.goal_radius)&(s[:,4]<=self.c.horizon)

    def observation(self,s):
        s=np.atleast_2d(s)
        return np.column_stack((s[:,:2]*2-1,s[:,2:4]/self.c.speed,1-s[:,4]/self.c.horizon,s[:,5:]))

    def advance(self,states,actions):
        s=np.ascontiguousarray(np.atleast_2d(states),dtype=np.float64);a=np.ascontiguousarray(np.atleast_2d(actions),dtype=np.float64)
        if s.shape!=(len(s),7) or a.shape!=(len(s),6) or not np.isfinite(s).all() or not np.isfinite(a).all():
            raise ValueError('Expected finite states and six actions')
        if np.any(s[:,4]>=self.c.horizon) or np.any(s[:,5:]<0):raise ValueError('Invalid time or allowance')
        o=np.empty_like(s);r=np.empty((len(s),4));contacts=np.empty(len(s),dtype=np.int32)
        self.lib.pinball_step(len(s),s.ctypes.data_as(self._d),a.ctypes.data_as(self._d),o.ctypes.data_as(self._d),
            r.ctypes.data_as(self._d),contacts.ctypes.data_as(self._n),self._v,self._o,len(self.offsets)-1,
            self.radius,self.c.force,self.c.speed,self.c.drag,self.c.correction_cap)
        return o,r,contacts

    def replay(self,actions,budgets=(0.,0.)):
        s=self.initial(budgets=budgets);states=[s[0].tolist()];residuals=[];hits=[];used=[]
        for a in actions:
            if self.success(s)[0] or s[0,4]>=self.c.horizon:break
            s,r,h=self.advance(s,a);states.append(s[0].tolist());residuals.append(r[0].tolist());hits.append(int(h[0]));used.append(list(a))
        return dict(states=states,actions=used,residuals=residuals,contacts=hits,won=bool(self.success(s)[0]),budgets=list(budgets))

    def dictionary(self):return dict(course=self.data,physics=asdict(self.c),variant='local swept-circle engine; original hard layout')
