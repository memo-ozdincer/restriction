from train import Model
import torch,numpy as np,json,sys,time
from pathlib import Path
torch.backends.cuda.matmul.allow_tf32=False
torch.backends.cudnn.allow_tf32=False
for path in sys.argv[1:]:
    md=json.load(open(path));m=Model(md['H']).to('cuda').double()
    m.load_state_dict({k:torch.tensor(v,dtype=torch.float64,device='cuda') for k,v in md['weights'].items()});results={}
    with torch.inference_mode():
        for L in (256,512,1024,2048):
            rng=np.random.default_rng(72621+L);b=np.array([np.resize(np.asarray(a),L) for a in ([0],[1],[0,1],[1,0],[0,0,1],[1,1,0])]+[np.eye(1,L,0).ravel(),np.eye(1,L,L-1).ravel()]+[rng.integers(0,2,L) for _ in range(8)]).astype(float)
            for kind in (['pure','mixed'] if 'reset-' in path else ['pure']):
                r=np.zeros_like(b);r[:,0]=1
                if kind=='mixed':
                    r[:8,L//4::L//4]=1;r[8:]=(rng.random((8,L))<.002).astype(float);r[:,0]=1
                obs=torch.tensor(np.stack([b,r],-1),device='cuda',dtype=torch.float64)
                y=np.zeros_like(b,dtype=int)
                for j in range(L):y[:,j]=b[:,j].astype(int)^(y[:,j-1]*(1-r[:,j]).astype(int) if j else 0)
                y=torch.tensor(y,device='cuda');x=m.enc(obs);h=x
                st=time.monotonic();lastwrong=torch.zeros_like(y)
                for t in range(1,4*L+9):
                    h=m.block(h+x);z=m.out(h).squeeze(-1);error=(z>0)!=y.bool();lastwrong=torch.where(error,t,lastwrong)
                    if t in (2*L+8,4*L+8):
                        er=error.cpu().numpy();res={'n':len(b),'correct':int((~er.any(1)).sum()),'exact_flags':(~er.any(1)).tolist(),'bit':float((~er).mean()),'first_error':np.where(er.any(1),er.argmax(1),-1).tolist(),'min_margin':float((z*(2*y-1)).min()),'last_wrong_max':lastwrong.max(1).values.cpu().tolist(),'seconds':time.monotonic()-st}
                        key=f'{kind}:{L}:{t}';results[key]=res;print(Path(path).name,key,res,flush=True)
                Path(Path(path).stem+'.gpu-stress.json').write_text(json.dumps(results,indent=2))
