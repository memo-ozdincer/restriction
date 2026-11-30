from mechanism import *
from mechanism import run as _unused
def main():
    out={}
    xa,xb,_,_=pairbank(17)
    rng=np.random.default_rng(20822);common=np.arange(N)%2;rng.shuffle(common)
    xa[:,33,:2]=common[:,None];xb[:,33,:2]=common[:,None]
    x=np.concatenate((xa,xb));y=np.zeros((len(x),W+1),int)
    for i,row in enumerate(x):
        k=int(row[0,3]);y[i,0]=k
        for j in range(1,W+1):
            k=(int(row[j,0])+int(row[j,1])+k)//2;y[i,j]=k
        assert k==carry.scalar_verify(row)
    assert np.array_equal(y[:N,33:],y[N:,33:])
    for mode in ('fixed','noise03','noise10','noise30','logit'):
      for seed in range(42,46):
        f=SRC/f'{mode}-{seed}.json';w={k:np.asarray(v,'f') for k,v in json.loads(f.read_text())['weights'].items()}
        h=np.zeros((len(x),W+1,len(w['out'])),'f');bx=x@w['obs']+w['bias'];rows=[]
        for t in range(1,T+1):
            near=np.zeros_like(h);near[:,1:]=h[:,:-1];h=np.tanh(h@w['self']+near@w['near']+bx)
            if t in TICKS:
                z=h@w['out']+w['ob'][0];hits=(z>0)==y
                rows.append({'tick':t,'between_native':float(hits[:,17:33].mean()),'after_native':float(hits[:,33:].mean()),
                 'after_both_correct':float((hits[:N,33:]&hits[N:,33:]).mean()),'after_final_both_correct':float((hits[:N,-1]&hits[N:,-1]).mean()),
                 'between_margin_delta':float(np.abs(z[:N,17:33]-z[N:,17:33]).mean()),
                 'after_margin_delta':float(np.abs(z[:N,33:]-z[N:,33:]).mean()),
                 'after_final_margin_delta':float(np.abs(z[:N,-1]-z[N:,-1]).mean()),
                 'after_hidden_delta':float(np.linalg.norm(h[:N,33:]-h[N:,33:],axis=-1).mean())})
        out[f.stem]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'records':rows}
        print(f.stem,rows[-1],flush=True)
    (ROOT/'reset_mechanism.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
if __name__=='__main__':main()
