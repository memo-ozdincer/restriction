"""Norm-matched PCGrad. No oracle input; root IDs are ordinary task labels."""
import numpy as np

def grad(policy, ss, aa, adv, denominator):
    g=[np.zeros_like(w) for w in policy.w]
    for j in range(0,len(ss),4096):
        s,a,b=ss[j:j+4096],aa[j:j+4096],adv[j:j+4096]
        p,x,h=policy.probs(s,True)
        z=-p
        z[np.arange(len(a)),a]+=1
        z*=b[:,None]/denominator
        g[2]+=h.T@z;g[3]+=z.sum(0)
        u=(z@policy.w[2].T)*(1-h*h)
        g[0]+=x.T@u;g[1]+=u.sum(0)
    return g

def pack(g):
    return np.concatenate([x.ravel() for x in g]).astype(np.float64)

def combine(group, ordinary, rng):
    """Group contributions use baseline denominator. Return aggregate and diagnostics."""
    orig=np.asarray(ordinary,np.float64)
    G=np.asarray(group,np.float64)
    n=np.linalg.norm(orig)
    D=G@G.T
    i,j=np.triu_indices(len(G),1)
    nonzero=(np.diag(D)[i]>0)&(np.diag(D)[j]>0)
    pairs=int(nonzero.sum())
    conflict=int(((D[i,j]<0)&nonzero).sum())
    # Explicit bit-for-bit no-conflict behavior.
    if not conflict or not n:
        return orig,dict(pairs=pairs,conflicts=conflict,cosine=1.,zero_projected=0)
    P=G.copy()
    for i in range(len(G)):
        for j in rng.permutation(len(G)):
            if j==i or D[j,j]==0:
                continue
            dot=P[i]@G[j]
            if dot<0:
                P[i]-=dot/D[j,j]*G[j]
    h=P.sum(0); m=np.linalg.norm(h)
    if not m:
        return np.zeros_like(orig),dict(pairs=pairs,conflicts=conflict,cosine=0.,zero_projected=1)
    return h*(n/m),dict(pairs=pairs,conflicts=conflict,cosine=float(h@orig/m/n),zero_projected=0)

def projected_train(policy, ss, aa, adv, root_ids, rng):
    g_orig=grad(policy,ss,aa,adv,len(ss))
    gs=[]
    for root in np.unique(root_ids):
        mask=(root_ids==root)
        gs.append(pack(grad(policy,ss[mask],aa[mask],adv[mask],len(ss))))
    combined,diag=combine(gs,pack(g_orig),rng)
    diag["aggregate_delta"]=float(np.linalg.norm(np.sum(gs,axis=0)-pack(g_orig)))
    if diag["conflicts"]==0:
        g=g_orig
    else:
        g=[]; offset=0
        for w in policy.w:
            g.append(combined[offset:offset+w.size].reshape(w.shape).astype(w.dtype))
            offset+=w.size
    if not any(np.any(q!=0) for q in g):
        return False,diag
    policy.n+=1
    for i in range(4):
        policy.m[i]=.9*policy.m[i]+.1*g[i]
        policy.v[i]=.999*policy.v[i]+.001*g[i]*g[i]
        policy.w[i]+=.008*(policy.m[i]/(1-.9**policy.n))/(np.sqrt(policy.v[i]/(1-.999**policy.n))+1e-8)
    return True,diag
