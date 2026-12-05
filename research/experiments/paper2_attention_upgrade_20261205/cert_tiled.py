"""Exact finite-representative theorem for all nonempty prefixes of motif^∞."""
from cert_periodic import *
from periodic_scan import motifs

def tile(c,B,p,L):
    c=np.asarray(c)
    return np.concatenate([c[:min(B,L)],np.tile(c[B:B+p],(max(0,L-B)//p+1,1))[:max(0,L-B)]]).tolist()
def repeat(m,L):return list(map(int,(m*(L//len(m)+1))[:L]))
def entry_tiled(m,c,B,r,tmax=128,prec=8192):
    """At tick t, index j>=t+1 has no dependence on boundary-flag position0.
    Therefore exact native entry for first tmax+p+1 cells is sufficient
    for all widths for any even t<=tmax with t+p+1>=B+p.
    """
    p=len(m);L=tmax+p+1
    w=const();ctx.prec=prec;w=const()
    b=repeat(m,L);x=enc(b,w);h=x
    C=[[exact(v) for v in row] for row in tile(c,B,p,L)]
    for t in range(1,tmax+1):
        # evaluate first t+1 affected sites plus p periodic interior.
        # Previous tail is exactly periodic in real dynamics; enclosures
        # retain a rigorously covering representative interval for each phase.
        # Need t+1 first cells affected (indices0..t), first unaffected index t+1.
        newlen=min(L,t+p+1)
        hx=step(h[:newlen],x[:newlen],w)
        if newlen<L:
            h=hx+[hx[t+1+(j-(t+1))%p] for j in range(newlen,L)]
        else:h=hx
        if t in (48,64,96,128) and t>=B:
            needed=t+p+1
            d=maxball(abs(a-b).abs_upper() for a,b in zip(flat(C[:needed]),flat(h[:needed])))
            print('native tiled entry',m,t,'distance',float(d.mid()),flush=True)
            if d<arb(r):
                ctx.prec=192
                return dict(tick=t,representative_cells=needed,prec=prec,distance=str(d))
    return dict(failure='native entry not enclosed',prec=prec)
def run(m,B=40,maxK=32):
    p=len(m);L=B+maxK+p+1; word=repeat(m,L)
    # Proposal from ordinary numerical settled states, then enforce exact dyadic repeated tile.
    old=getphases(repeat(m,max(L,128)))
    C=[tile(c,B,p,L) for c in old]
    q=prove(word,C,maxK)
    if 'K' not in q:return q
    assert L>=B+q['K']+p+1 and q['K']%2==0
    q['tile']={'motif':m,'B':B,'p':p,'representative_cells':L,'maxK':maxK}
    print('TILED RETURN PASS',m,q['K'],q['r'],q['epsilon'],flush=True)
    q['entry']=entry_tiled(m,C[0],B,q['r'])
    return q
if __name__=='__main__':
    m=sys.argv[2];t=time.time()
    try:q=run(m)
    except (ArithmeticError,ValueError,OverflowError) as e:q=dict(failure=str(e))
    q['model_sha256']=hashlib.sha256(raw).hexdigest();q['seconds']=time.time()-t
    (P/f'tiled-{m}.json').write_text(json.dumps(q,indent=2))
    print('DONE TILED',m,q.get('entry',q.get('failure')),q['seconds'],flush=True)
