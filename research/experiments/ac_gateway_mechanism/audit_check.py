"""Independent small-graph finite-difference check of audit-only derivatives."""
import baseline as b, audit as a, numpy as np
b.ST,b.T,b.L=b.graph(6);b.F=b.encode(b.ST)
p=b.Policy(99)
rs=np.array([5,20,60,100]);w=np.full(4,.25);P=a.matrix(p);V=a.backward(P,b.L==2,8)
g=a.exact_gradient(p,P,V,rs,w)
o=0
for i,v in enumerate(p.w):
    v0=v.copy()
    d=np.random.default_rng(111+i).normal(size=v.shape).astype('f');d/=np.linalg.norm(d)
    eps=.003
    v[:]=v0+eps*d
    vp=a.backward(a.matrix(p),b.L==2,8)[-1,rs]@w
    v[:]=v0-eps*d
    vm=a.backward(a.matrix(p),b.L==2,8)[-1,rs]@w
    v[:]=v0
    an=g[o:o+v.size]@d.ravel()
    print(i,an,(vp-vm)/(2*eps),abs(an-(vp-vm)/(2*eps)))
    assert abs(an-(vp-vm)/(2*eps))<1e-5
    o+=v.size
