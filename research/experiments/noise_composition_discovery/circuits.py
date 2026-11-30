import importlib.util,json,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('nand',ROOT.parent/'noise_nand_tree/run.py');nand=importlib.util.module_from_spec(spec);spec.loader.exec_module(nand)
class Circuit:
    def __init__(self,n):
        self.n=n;self.ch=[(-1,-1)]*(n+1);self.depth=[0]*(n+1);self.zero=n
    def nd(self,a,b):
        i=len(self.ch);self.ch.append((a,b));self.depth.append(max(self.depth[a],self.depth[b])+1);return i
    def xor(self,a,b):
        c=self.nd(a,b);return self.nd(self.nd(a,c),self.nd(b,c))
    def and_(self,a,b):
        q=self.nd(a,b);return self.nd(q,q)
    def or_(self,a,b):return self.nd(self.nd(a,a),self.nd(b,b))
    def add(self,A,B):
        assert len(A)==len(B);c=self.zero;O=[]
        for a,b in zip(A,B):
            q=self.xor(a,b);O.append(self.xor(q,c));c=self.or_(self.and_(a,b),self.and_(q,c))
        return O+[c]
def build(kind,n):
    c=Circuit(2*n if kind!='popcount' else n)
    if kind=='add':O=c.add(list(range(n)),list(range(n,2*n)))
    elif kind=='mul':
        O=[c.zero]*(2*n)
        for j in range(n):
            B=[c.zero]*j+[c.and_(i,n+j) for i in range(n)]+[c.zero]*(n-j)
            O=c.add(O,B)[:2*n]
    else:
        # Binary tree of additions of one-bit inputs.
        L=[[i] for i in range(n)]
        while len(L)>1:
            Q=[]
            for j in range(0,len(L),2):
                if j+1==len(L):Q.append(L[j]);continue
                a,b=L[j:j+2];k=max(len(a),len(b));Q.append(c.add(a+[c.zero]*(k-len(a)),b+[c.zero]*(k-len(b))))
            L=Q
        O=L[0]
    # Reverse topological numbering to original NAND root-first convention.
    mp={i:len(c.ch)-1-i for i in range(len(c.ch))};ch=np.array([(mp[a],mp[b]) if a>=0 else (-1,-1) for a,b in reversed(c.ch)])
    return c,ch,np.array([mp[i] for i in O]),mp
def bank(kind,n,seed,N=64):
    c,ch,outs,mp=build(kind,n);rng=np.random.default_rng(seed);A=rng.integers(0,2,size=(N,n));B=rng.integers(0,2,size=(N,n));av=[sum(int(b)<<i for i,b in enumerate(a)) for a in A];bv=[sum(int(b)<<i for i,b in enumerate(a)) for a in B]
    yv=[a+b for a,b in zip(av,bv)] if kind=='add' else [a*b for a,b in zip(av,bv)] if kind=='mul' else [a.bit_count() for a in av]
    y=np.array([[(v>>i)&1 for i in range(len(outs))] for v in yv]);vl=np.zeros((N,len(ch)),int)
    for i in range(c.n):vl[:,mp[i]]=A[:,i] if i<n else B[:,i-n]
    for i in range(len(ch)-1,-1,-1):
        a,b=ch[i]
        if a>=0:vl[:,i]=1-vl[:,a]*vl[:,b]
    assert np.array_equal(vl[:,outs],y)
    lf=ch[:,0]<0;x=np.zeros((N,len(ch),3),'f');x[:,lf,0]=1-vl[:,lf];x[:,lf,1]=vl[:,lf];x[:,~lf,2]=1
    md=max(c.depth);return ch,outs,x,y,md
def execute(w,ch,outs,x,T):
    B,N,_=x.shape;H=len(w['out']);h=np.zeros((B,N,H),'f');bx=x@w['obs']+w['bias'];ix=np.flatnonzero(ch[:,0]>=0);a,b=ch[ix].T
    for _ in range(T):
        near=np.zeros_like(h);near[:,ix]=h[:,a]+h[:,b];h=np.tanh(h@w['self']+near@w['near']+bx)
    return nand.sigmoid(h[:,outs]@w['out']+w['ob'][0])
def main():
    models=[]
    for f in (ROOT.parent/'noise_generalization_panel/results/noise_nand_tree/results').glob('*.json'):
        if f.stem=='summary':continue
        r=json.load(open(f))
        if r['mode'] in ('fixed','noise30'):models.append(r)
    assert len(models)==8;R=[]
    for kind,n in [('add',8),('add',32),('mul',4),('mul',8),('popcount',16),('popcount',64)]:
        ch,o,x,y,D=bank(kind,n,66100+n);h=hashlib.sha256(ch.tobytes()+o.tobytes()+x.tobytes()+y.tobytes()).hexdigest()
        for r in models:
            w={k:np.array(v,'f') for k,v in r['weights'].items()};p=np.concatenate([execute(w,ch,o,x[i:i+4],2*(D+1)) for i in range(0,len(x),4)]);q=np.where(y,p,1-p)
            R.append(dict(kind=kind,width=n,seed=r['seed'],mode=r['mode'],nodes=len(ch),depth=D,outputs=len(o),n=len(y),greedy_word=int(((p>.5)==y).all(1).sum()),greedy_bit=float(((p>.5)==y).mean()),expected_word=float(q.prod(1).mean()),sha256=h))
        print(kind,n,len(ch),D,[(m,round(np.mean([r['expected_word'] for r in R if r['kind']==kind and r['width']==n and r['mode']==m]),4),sum(r['greedy_word'] for r in R if r['kind']==kind and r['width']==n and r['mode']==m)) for m in ('fixed','noise30')],flush=True)
    (ROOT/'circuits.json').write_text(json.dumps(R,indent=2)+'\n')
if __name__=='__main__':main()
