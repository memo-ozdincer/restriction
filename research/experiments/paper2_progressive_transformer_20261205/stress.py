from diagnose import *
import time
if __name__=='__main__':
    for path in __import__('sys').argv[1:]:
        md,w=model(path);res={}
        for L in (256,512,1024,2048):
            rng=np.random.default_rng(72621+L);b=np.array([np.resize(np.asarray(a),L) for a in ([0],[1],[0,1],[1,0],[0,0,1],[1,1,0])]+[np.eye(1,L,0).ravel(),np.eye(1,L,L-1).ravel()]+[rng.integers(0,2,L) for _ in range(8)]).astype(float)
            for kind in (['pure','mixed'] if md.get('qualifies') and 'reset-' in path else ['pure']):
                r=np.zeros_like(b);r[:,0]=1
                if kind=='mixed':
                    r[:8,L//4::L//4]=1;r[8:]=(rng.random((8,L))<.002).astype(float);r[:,0]=1
                obs=np.stack([b,r],-1);x=obs@w['enc.weight'].T+w['enc.bias'];h=x.copy();y=np.zeros_like(b,dtype=int)
                for j in range(L):y[:,j]=b[:,j].astype(int)^(y[:,j-1]*(1-r[:,j]).astype(int) if j else 0)
                st=time.monotonic();lastwrong=np.zeros_like(y,dtype=int)
                for t in range(1,4*L+9):
                    h=step(h,x,w);z=(h@w['out.weight'].T+w['out.bias']).squeeze(-1);err=(z>0)!=y
                    lastwrong[err]=t
                    if t in (2*L+8,4*L+8):
                        key=f'{kind}:{L}:{t}';res[key]={'n':len(b),'correct':int((~err.any(1)).sum()),'exact_flags':(~err.any(1)).tolist(),'bit':float((~err).mean()),'first_error':np.where(err.any(1),err.argmax(1),-1).tolist(),'min_margin':float((z*(2*y-1)).min()),'last_wrong_max':lastwrong.max(1).tolist(),'seconds':time.monotonic()-st}
                        print(Path(path).name,key,res[key],flush=True)
                Path(Path(path).stem+'.stress.json').write_text(json.dumps(res,indent=2))
