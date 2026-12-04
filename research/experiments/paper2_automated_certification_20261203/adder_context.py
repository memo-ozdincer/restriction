from synthesize import *
import synthesize as base
K=2
def pair_triples(k):
    for l in range(1,k+1):
        for initial_c in range(2):
            for pairs in product(product(range(2),repeat=2), repeat=l):
                s=[];c=initial_c
                for a,b in pairs:
                    s.append(f'{a}{b}{c}');c=(a+b+c)//2
                yield tuple(s)
def name(t):return 'B'+'_'.join(t)
def grammar_ctx(kind,w):
    assert kind=='addition'
    vals={'L0':0,'L1':1};obs={'L0':np.array([0,0,1,0]),'L1':np.array([0,0,1,1])}
    out={'L0':[],'L1':[]};opts={'L0':[()],'L1':[()]}
    C=list(pair_triples(K));mapping={t:name(t) for t in C}
    for t,k in mapping.items():
        a,b,c=map(int,t[-1]);s=a+b+c
        vals[k]=s//2;obs[k]=np.array([a,b,0,0]);out[k]=[(w['sum'],w['sum_b'][0],s%2),(w['carry'],w['carry_b'][0],s//2)]
    for t,k in mapping.items():
        if len(t)==1:opts[k]=[(f'L{t[0][-1]}',)]
        elif len(t)<K:opts[k]=[(mapping[t[:-1]],)]
        else:opts[k]=[(mapping[t[:-1]],)]+[(q,) for u,q in mapping.items() if len(u)==K and u[1:]==t[:-1]]
        assert all(vals[p[0]]==int(t[-1][-1]) for p in opts[k])
    return vals,obs,opts,out,w['near']
def sample_ctx(kind,w):
    assert kind=='addition';rng=np.random.default_rng(83195);H=len(w['bias']);N=33
    # Every possible prefix included once; additional suffix random.
    B=2*4**K;x=np.zeros((B,N,4));x[:,1:,:2]=rng.integers(2,size=(B,N-1,2));x[:,0,2]=1
    for i,(c,pairs) in enumerate(product(range(2),product(product(range(2),repeat=2),repeat=K))):
        x[i,0,3]=c;x[i,1:K+1,:2]=pairs
    code=np.empty((B,N),object)
    for i in range(B):
        c=int(x[i,0,3]);code[i,0]=f'L{c}';hist=[]
        for j in range(1,N):
            a,b=map(int,x[i,j,:2]);hist.append(f'{a}{b}{c}');c=(a+b+c)//2;code[i,j]=name(hist[-K:])
    h=np.zeros((B,N,H));bx=x@w['obs']+w['bias'];near=np.zeros_like(h)
    for t in range(128):near[:,1:]=h[:,:-1];h=np.tanh(h@w['self']+near@w['near']+bx)
    g={}
    for k in grammar_ctx(kind,w)[0]:
        q=h[code==k];assert len(q),k;g[k]=np.array([q.min(0),q.max(0)])
    return g
def run_arg(arg):
    global K; K,p=arg; r=json.loads(p.read_text());w={k:np.asarray(v,dtype='d') for k,v in r['weights'].items()};base.grammar=grammar_ctx;base.sample=sample_ctx;start=time.monotonic()
    # Numeric proposal global initialization for gate only; for leaf entry,
    # avoid rejecting candidate before exact native-zero checker.
    B,d=base.synth('addition',w);z=base.proof('addition',w,B,native_zero=True) if d['stage'] in ('proposal_ready','entry') else dict(proved=False,failed='synthesis_'+d['stage'])
    return dict(K=K,panel=p.name,source=str(p.relative_to(EX)),source_sha=hashfile(p),empirical_qualified=r['eval']['32-random']['64']['greedy']==512,proposal={k:b.tolist() for k,b in B.items()},diagnostics=d,proof=z,seconds=time.monotonic()-start)
def main():
    a=EX/'noise_addition_selected/results';pairs=[(k,a/f'{m}-{s}.json') for k,m,s in product((2,3),('fixed','noise10','noise30','logit'),range(3))]
    dst=HERE/'adder_context';dst.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=6) as pool:
        for r in pool.map(run_arg,pairs):
            (dst/f"K{r['K']}-{r['panel']}").write_text(json.dumps(r,indent=2)+'\n')
            print(r['K'],r['panel'],r['diagnostics'],r['proof']['proved'],flush=True)
if __name__=='__main__':main()
