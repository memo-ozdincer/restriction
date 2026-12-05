"""Check temporal and transitive certificates with pure integer arithmetic."""
import json,itertools as it,collections,glob,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'consequence_routing'
def compress(g):
    return [a for a,_ in it.groupby(tuple(sorted(x)) for x in g)]
def independently_check_graph(n,g,d):
    gs=compress(g)
    nodes={tuple(x):i for i,x in enumerate(d['nodes'])}
    assert len(nodes)==1+(n-2)*len(gs) and nodes[-1,-1]==0
    observations=collections.defaultdict(list)
    for t,(a,b) in enumerate(gs):
        for c in range(n):
            if c in (a,b): continue
            u=nodes[t,c]
            for op in (a,b):
                observations[tuple(sorted((op,c)))].append((t,u,int(op>c)))
    expected=[]
    for p,obs in observations.items():
        t0,u0,s0=-1,0,0
        for t,u,s in obs:
            expected.append((u0,u,s0^s,p,t0,t));t0,u0,s0=t,u,s
    actual=[(u,v,s,tuple(p),start,end) for u,v,s,p,start,end in d['edges']]
    assert sorted(expected)==sorted(actual)
def check_cycles(d):
    usage=collections.Counter(); total=0
    for c in d['certificate']:
        w=c['weight'];assert w>0
        parity=0;degrees=collections.Counter()
        for i in c['edges']:
            u,v,s,*_=d['edges'][i];degrees[u]+=1;degrees[v]+=1;parity^=s
            usage[i]+=w
        assert all(v%2==0 for v in degrees.values()) and parity==1
        total+=w
    assert max(usage.values())<=d['den']
    lower=(total+d['den']-1)//d['den']
    assert lower==d['log'][-1]['lower']
    return lower,total,d['den']
def check_lp(n,g,d,path,combined):
    a=np.load(path); y=a['y'].tolist();z=a['z'].tolist();den=int(a['den']);assert den>0
    g=compress(g);pairs=list(it.combinations(range(n),2));pid={p:i for i,p in enumerate(pairs)};P=len(pairs);K=len(g)*P
    resid=[0]*K+[den]*K;num=0;i=0
    # inequalities all q_t differences and x_t
    for j in range(K):
      w,v=y[i:i+2];i+=2;assert w<=0 and v<=0
      resid[j]-=w-v;resid[K+j]+=w+v
      if j>=P:resid[j-P]+=w-v
    if combined:
      for cert in d['certificate']:
        w=y[i];i+=1;assert w<=0;num-=w
        for e in cert['edges']:
          u,v,s,p,start,end=d['edges'][e]
          for t in range(start+1,end+1):resid[K+t*P+pid[tuple(p)]]+=w
    triples=list(it.combinations(range(n),3))
    for t,tri,s in a['cuts'].tolist():
      assert s in (-1,1) and 0<=t<len(g) and 0<=tri<len(triples)
      w=y[i];i+=1;assert w<=0;num+=w*((s+1)//2)
      x,b,c=triples[tri]
      for p,sign in (((x,b),s),((b,c),s),((x,c),-s)):resid[t*P+pid[p]]-=w*sign
    assert i==len(y)
    j=0
    for t,(a0,b) in enumerate(g):
      for c in range(n):
        if c in (a0,b):continue
        w=z[j];j+=1;sa=int(a0>c);sb=int(b>c);num+=w*(sb-sa)
        resid[t*P+pid[tuple(sorted((a0,c)))]]-=w*(1-2*sa)
        resid[t*P+pid[tuple(sorted((b,c)))]]+=w*(1-2*sb)
    assert j==len(z)
    num+=sum(min(0,v) for v in resid)
    assert num==int(a['num'])
    return (num+den-1)//den,num,den
def main():
    out={}; witnesses={w['name']:w for w in json.load(open(HERE/'parity_witness.json'))}
    for r in json.load(open(OLD/'scale.json'))['circuits']:
        name=r['name'];n=int(name.split('n')[-1]);g=r['interactions'];d=json.load(open(HERE/(name+'-temporal.json')))
        independently_check_graph(n,g,d)
        lower,num,den=check_cycles(d)
        witness=witnesses[name]['assignment']
        assert len(witness)==len(d['nodes']) and witness[0]==0 and set(witness)<={0,1}
        cost=sum((witness[u]^witness[v])!=s for u,v,s,*_ in d['edges'])
        assert lower==cost==witnesses[name]['cost']
        check=dict(relaxation_exact=cost,lower=lower,numerator=num,denominator=den,lp_checks={})
        for path in sorted(HERE.glob(name+'-*.npz')):
            check['lp_checks'][path.name]=check_lp(n,g,d,path,'combined' in path.name)
        out[name]=check
    (HERE/'temporal_check.json').write_text(json.dumps(out,indent=1)+'\n')
    print(out)
if __name__=='__main__':main()
