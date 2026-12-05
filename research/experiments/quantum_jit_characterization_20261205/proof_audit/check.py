import itertools as it, collections as co, json
N=7
E=list(it.combinations(range(N),2));bits={e:1<<i for i,e in enumerate(E)}
def bit(a,b):return bits[tuple(sorted((a,b)))] if a!=b else 0
def cyc(p):
    seen=set();out=[]
    for i in range(N):
        if i in seen:continue
        c=[];j=i
        while j not in seen:seen.add(j);c.append(j);j=p[j]
        if len(c)>1:out.append(c)
    return out
def scenario(name,edges,p,gate,tf=False,cf=False):
    required=sum(bit(*e) for e in edges)
    forbidden=sum(bit(*e) for e in it.combinations(range(4),2) if e not in edges)
    unknown=[b for b in bits.values() if not (required|forbidden)&b]
    Gs=[]
    tri=[sum(bit(*e) for e in it.combinations(t,2)) for t in it.combinations(range(N),3)]
    pent=[]
    if cf:
        for a in it.combinations(range(N),5):
            for path in it.permutations(a[1:]):
                cyc5=(a[0],)+path;pent.append(sum(bit(cyc5[i],cyc5[(i+1)%5]) for i in range(5)))
    for x in range(1<<len(unknown)):
        m=required|sum(b for i,b in enumerate(unknown) if x>>i&1)
        if tf and any(m&t==t for t in tri):continue
        if cf and any(m&t==t for t in pent):continue
        Gs.append(m)
    # first swap must make gate adjacent, since original motif supplies a common neighbor.
    pos=[p.index(g) for g in gate]
    cases=co.Counter();examples={}
    for s in E:
        if not any(i in s for i in pos):continue
        r=list(p);r[s[0]],r[s[1]]=r[s[1]],r[s[0]]
        newpos=[r.index(g) for g in gate];must=bit(*s)|bit(*newpos)
        for t in [None]+E:
            h=list(r)
            if t:h[t[0]],h[t[1]]=h[t[1]],h[t[0]]
            perm=[bit(h[a],h[b]) for a,b in E]
            ms=must|(bit(*t) if t else 0)
            for m in Gs:
                if m&ms!=ms:continue
                if any(bool(m&(1<<i))!=bool(m&b) for i,b in enumerate(perm)):continue
                key=(s,t,tuple(h));cases[key]+=1;examples[key]=m
    rows=[]
    for (s,t,h),num in cases.items():rows.append(dict(s=s,t=t,h=h,cycles=cyc(h),count=num,example=examples[s,t,h]))
    return dict(name=name,completions=len(Gs),cases=rows)
out=[
scenario('paw',[(0,1),(0,2),(0,3),(1,2)],[2,1,3,0,4,5,6],(0,1)),
scenario('claw_tf_c5free',[(0,1),(1,2),(1,3)],[1,2,0,3,4,5,6],(1,3),True,True),
scenario('p4_tf',[(0,1),(1,2),(2,3)],[1,0,3,2,4,5,6],(1,2),True,False)]
with open('results.json','w') as f:json.dump(out,f,indent=2)
for r in out:print(r['name'],r['completions'],len(r['cases']),sorted(set(str(x['cycles']) for x in r['cases'])))
