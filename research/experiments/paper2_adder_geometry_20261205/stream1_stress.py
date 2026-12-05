from native import *
rng=np.random.default_rng(110294)
def bank(W,N):
    ww=[];cc=[];kinds=[]
    for i in range(N//2):
        if i%4==0:z=rng.integers(1,3,W)
        elif i%4==1:
            z=rng.integers(1,3,W);q=rng.integers(W);z[q:]=3-z[q:]
        elif i%4==2:
            z=rng.integers(1,3,W);q=int(rng.integers(1,W-1));z[q]=rng.choice([0,3])
        else:
            z=np.ones(W,int);j=0
            while j<W:
                k=int(rng.integers(1,24));z[j:j+k]=rng.integers(1,3);j+=k
        for c in (0,1):ww.append(z);cc.append(c);kinds.append(i%4)
    return np.asarray(ww),np.asarray(cc),np.asarray(kinds)
if __name__=='__main__':
    p,w=load(1);all=[]
    for W,N in [(256,512),(512,256)]:
        ww,cc,kinds=bank(W,N);horizons=[4*W+64];t0=time.time();m,s,c=evaluate(w,ww,cc,horizons)[horizons[0]]
        out={'W':W,'N':N,'T':horizons[0],'wrong':int((m<=0).sum()),'minimum_margin':float(m.min()),'witnesses':[],'seconds':time.time()-t0}
        for i in np.unique(np.r_[np.where(m<=0)[0],np.argmin(m)]):
            out['witnesses'].append({'index':int(i),'word':ww[i].tolist(),'carry':int(cc[i]),'kind':int(kinds[i]),'margin':float(m[i]),'worst_sum_position':int(s[i].argmin())})
        all.append(out);print(W,N,out['wrong'],out['minimum_margin'],out['seconds'],flush=True);(P/'stream1-stress.json').write_text(json.dumps(all,indent=2)+'\n')
