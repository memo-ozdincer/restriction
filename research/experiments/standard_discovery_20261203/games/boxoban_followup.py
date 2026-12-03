from boxoban import *

def graph(b,rd,mode,cap=50000):
    i,f,g,bb,p,_=b;q=[(bb,p,[])];seen={(bb,min(reach(f,bb,p,10)))};expanded=0
    for bb,p,path in q:
        if bb==g:assert replay(f,b[3],b[4],path,10)[0]==g;return dict(solved=True,expanded=expanded,walk=path)
        if expanded>=cap:return dict(solved=False,expanded=expanded,exhausted=False)
        expanded+=1;ac=actions(f,bb,p,10)
        if not ac:continue
        nxt=[apply(bb,a) for a in ac];val=[heuristic(bn,rd) for bn,pn in nxt];limit=min(val) if mode=='greedy' else heuristic(bb,rd)
        for a,(bn,pn),v in zip(ac,nxt,val):
            if mode=='greedy' and v!=limit or mode=='nonincrease' and v>limit:continue
            cid=(bn,min(reach(f,bn,pn,10)))
            if cid not in seen:seen.add(cid);q.append((bn,pn,path+a[3]))
    return dict(solved=False,expanded=expanded,exhausted=True)

def run2(bs,tables,kind,w,ticks,reps,seed):
    B=reps*len(bs);bs=[b for b in bs for _ in range(reps)];ts=[t for t in tables for _ in range(reps)];st=[(b[3],b[4]) for b in bs];paths=[[] for _ in bs];pushs=[[] for _ in bs];done=np.zeros(B,bool);rnd=np.random.default_rng(seed)
    for step in range(80):
        u=rnd.random(B);live=np.flatnonzero(~done)
        if not len(live):break
        bb=[bs[j] for j in live];vv=[st[j] for j in live];x,m,c,ok,acts=inputs(bb,vv,10)
        if kind.startswith('model'):p=forward(w,x,m,c,ok,10,ticks)
        else:
            e=float(kind);p=np.zeros_like(ok,float)
            for k,i in enumerate(live):
                a=acts[k]
                if not a:p[k,0]=1;continue
                vals=np.array([heuristic(apply(st[i][0],q)[0],ts[i][1]) for q in a]);opt=vals==vals.min();p[k,:len(a)]=(1-e)*opt/opt.sum()+e/len(a)
        choose=np.minimum((u[live,None]>=p.cumsum(1)).sum(1),ok.sum(1)-1)
        for k,j in enumerate(live):
            if not acts[k]:done[j]=True;continue
            a=acts[k][choose[k]];st[j]=apply(st[j][0],a);paths[j].extend(a[3]);pushs[j].append([a[0],a[1],float(p[k,choose[k]])]);done[j]=st[j][0]==bs[j][2]
    out=[]
    for b,s,m,q in zip(bs,st,paths,pushs):
        assert replay(b[1],b[3],b[4],m,10)==s;out.append(dict(level=b[0],won=s[0]==b[2],pushes=q,walk=m,final=[list(s[0]),int(s[1])]))
    return out

def annotate(b,row,rd):
    _,f,g,bb,p,_=b;records=[]
    for x,y,prob in row['pushes']:
        ac=actions(f,bb,p,10);val=[heuristic(apply(bb,q)[0],rd) for q in ac];i=next(i for i,a in enumerate(ac) if a[:2]==(x,y));a=ac[i];h0=heuristic(bb,rd);h1=val[i];records.append(dict(boxes=bb,player=p,chosen=[x,y],prob=prob,bound=h0,next=h1,min_neighbor=min(val),legal=[[a[0],a[1],v] for a,v in zip(ac,val)]));bb,p=apply(bb,a)
    assert bb==g;return records

def main():
    t=time.time();bs=parse();tabs=[htables(b[1],b[2],10) for b in bs];select={353,959,607};chosen=[i for i,b in enumerate(bs) if b[0] in select];graphres={};old=json.load(gzip.open(P/'boxoban_raw.json.gz','rt'));examples={}
    for i in chosen:
        b=bs[i];graphres[b[0]]={k:graph(b,tabs[i][1],k) for k in ('greedy','nonincrease')};print('exact support',b[0],graphres[b[0]],flush=True)
        rows=[]
        for kind,rr in old.items():
            if kind.startswith('model'):
                rr=[r for r in rr if r['level']==b[0] and r['won']]
                if rr:
                    r=min(rr,key=lambda r:len(r['pushes']));an=annotate(b,r,tabs[i][1]);rows.append(dict(arm=kind,pushes=len(an),up=sum(a['next']>a['bound'] for a in an),off_min=sum(a['next']>a['min_neighbor'] for a in an),trace=an))
        examples[b[0]]=rows
    res={};raw={}
    for e in (.05,.1,.2,.4,.8):
        k=str(e);r=run2(bs,tabs,k,None,0,4,483588);raw[k]=r;res[k]={'wins':sum(x['won'] for x in r),'solved_levels':sorted(set(x['level'] for x in r if x['won']))};print('epsilon',k,res[k],flush=True)
    smallraw={};small={};sub=[bs[i] for i in chosen];subtab=[tabs[i] for i in chosen]
    for k in ('0.0','0.05','0.1','0.2','0.4','0.8','model-fixed-43','model-noise-44'):
        w=load(MODELS/(k[6:]+'.json')) if k.startswith('model') else None;r=run2(sub,subtab,k,w,6,32,763553);smallraw[k]=r;small[k]={b[0]:sum(x['won'] for x in r if x['level']==b[0]) for b in sub};print('focus',k,small[k],flush=True)
    with gzip.open(P/'boxoban_followup_raw.json.gz','wt') as f:json.dump(dict(full=raw,focus=smallraw),f,separators=(',',':'))
    (P/'boxoban_followup.json').write_text(json.dumps(dict(seconds=time.time()-t,graph=graphres,examples=examples,full=res,focus=small),indent=2))
if __name__=='__main__':main()
