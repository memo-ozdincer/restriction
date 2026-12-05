"""Fixed-candidate verification, no search. Replay source model hash and all exact obligations."""
from cert_periodic import *
from cert_tiled import tile,repeat
import glob

def norm_products(J,K):
    A=[identity(len(J[0])),identity(len(J[0]))]
    n=[[arb(1)],[arb(1)]]
    for t in range(1,K+1):
        for s in (0,1):
            A[s]=mul(J[(s+t-1)%2],A[s])
            n[s].append(normblocks(A[s]))
    return n
def compare_entry(p,c,wrd,t):
    ctx.prec=8192;w=const()
    x=enc(wrd,w);h=x
    for _ in range(t):h=step(h,x,w)
    dist=maxball(abs(a-b).abs_upper() for a,b in zip(flat(h),[exact(v) for row in c for v in row]))
    assert len(h)==len(c)
    assert dist<arb(p['r']), ('native entry',str(dist))
    ctx.prec=192
    return str(dist)
def check(p,wrong=False):
    ctx.prec=256
    assert p['model_sha256']==hashlib.sha256(raw).hexdigest()
    K=p['K'];R=arb(p['R']);r=arb(p['r']);eps=arb(p['epsilon'])
    assert K>0 and K%2==0 and R>r and r>0 and eps>=0
    word=p['word'];C=[[[exact(v) for v in row] for row in cen] for cen in p['centers']]
    assert len(C)==2 and len(C[0])==len(C[1])==len(word)
    w=const();x=enc(word,w)
    J=[localJ(c,x,w) for c in C]
    JI=[localJ(balls(c,R),x,w) for c in C]
    E=[diffnorm(a,b) for a,b in zip(JI,J)]
    delta=[maxball(abs(a-b).abs_upper() for a,b in zip(flat(step(C[s],x,w)),flat(C[1-s]))) for s in (0,1)]
    M=[min_margin(balls(c,R),word,w) for c in C]
    if wrong:
        y=list(word); y[-1]=1-y[-1]
        # Same model/input/hidden states, force opposite required label at last position.
        try:min_margin(balls(C[0],R),y,w)
        except ArithmeticError:return {'negative':'wrong target readout rejected'}
        raise AssertionError('wrong target accepted')
    a=norm_products(J,K);B=[r]
    for t in range(1,K+1):
        bt=a[0][t]*r+sum(a[(j+1)%2][t-j-1]*(delta[j%2]+eps+E[j%2]*B[j]) for j in range(t))
        B.append(bt);assert bt<R, ('outer',t,str(bt))
    assert B[-1]<r,'return'
    ret={'K':K,'R':p['R'],'r':p['r'],'epsilon':p['epsilon'],'margins':[str(v) for v in M],'max_bound':str(maxball(B)),'return_bound':str(B[-1]),'nominal_product_norms':[str(a[0][-1]),str(a[1][-1])]}
    T=p['entry']['tick'];assert T%2==0
    if 'tile' in p:
        d=p['tile'];m=d['motif'];b=d['B'];q=d['p'];L=d['representative_cells']
        assert q==len(m) and sum(map(int,m))%2==0
        assert L==len(word) and L>=b+K+q+1
        assert word==repeat(m,L)
        for c in p['centers']:assert tile(c,b,q,L)==c, 'not exact tile'
        # Every local row depends at most on its self and previous site.
        # Any t-product row with index>=B+t+1 can translate by a multiple
        # of q into [B+t+1,B+t+q], within certificate width. Short widths
        # are prefixes and local output/row checks thus identical.
        assert T>=b and T+q+1>=b+q
        Lentry=T+q+1
        assert Lentry==p['entry']['representative_cells']
        wrd=repeat(m,Lentry);c=tile(p['centers'][0],b,q,Lentry)
        ret['entry_distance']=compare_entry(p,c,wrd,T)
        ret['scope']={'all_nonempty_prefixes_of':m+'^infinity','return_representative_width':L,'native_representative_width':Lentry,'boundary_profile':b,'period':q}
    else:
        ret['entry_distance']=compare_entry(p,p['centers'][0],word,T)
        ret['scope']={'word':word}
    ret['entry_tick']=T
    return ret
if __name__=='__main__':
    files=sys.argv[2:] or sorted(glob.glob('proof-*.json'))+['tiled-0011.json']
    out={}
    for f in files:
        p=json.load(open(f))
        if p.get('entry',{}).get('tick') is None:
            out[f]={'uncertified':p.get('failure',p.get('entry',{}).get('failure'))}
        else:
            start=time.time()
            out[f]=check(p);out[f]['replay_seconds']=time.time()-start
            if 'tile' in p:out[f]['negative_control']=check(p,True)
        print(f,str(out[f].get('scope')),out[f].get('entry_tick'),out[f].get('uncertified'),flush=True)
        # atomic independent replay log per process
        dest=Path('replay-' + Path(f).stem+'.json')
        dest.write_text(json.dumps(out[f],indent=2))
