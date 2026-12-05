import argparse,json,math,itertools,time,hashlib
from pathlib import Path
import torch,numpy as np
from train import Model,simulate
def evaluate(m):
    result={}
    with torch.inference_mode():
        for L in (2,3,4,5,6,7,8,16,32,64):
            b=np.array(list(itertools.product([0,1],repeat=L)),dtype='f') if L<=8 else np.random.default_rng(50100+L).integers(0,2,(128,L)).astype('f')
            y=(b.cumsum(1)%2).astype(bool);mask=(b[:,:3]==np.array([0,1,1])).all(1) if L>=3 else np.zeros(len(b),bool)
            x=m.enc(m.inputs(torch.from_numpy(b)));h=x
            for t in range(1,4*L+9):
                h=m.block(h+x)
                if t in (2*L+8,4*L+8):
                    z=m.out(h).squeeze(-1).numpy()
                    correct=(z>0)==y;words=correct.all(1)
                    result[f'{L}:{t}']={'correct':int(words.sum()),'n':len(b),'bit':float(correct.mean()),'prefix011_correct':int(words[mask].sum()),'prefix011_n':int(mask.sum()),'prefix011_third_correct':int(correct[mask,2].sum()) if mask.any() else 0,'non011_correct':int(words[~mask].sum()),'non011_n':int((~mask).sum())}
    return result
if __name__=='__main__':
    p=Path(__file__).parent
    raw=(p/'progressive-h8-s42.json').read_bytes()
    d=json.loads(raw);q=json.loads((p/'wrong-prefix.json').read_text())
    assert q['model_sha256']==hashlib.sha256(raw).hexdigest()
    cert=next(a for a in q['proofs'] if 'verified' in a);assert cert['word']==[0,1,1]
    center=torch.tensor(cert['center'],dtype=torch.float32);radius=float(cert['R'])*float(cert['r_factor'])
    budget=1200000;results={}
    for arm in ('frozen','native','box','center'):
        rng=np.random.default_rng(67201);torch.manual_seed(67201);m=Model(d['H'])
        m.load_state_dict({k:torch.tensor(v,dtype=torch.float32) for k,v in d['weights'].items()})
        opt=torch.optim.AdamW(m.parameters(),lr=.0001);used=0;n=0;start=time.monotonic();reports=[]
        while arm!='frozen':
            T=int(rng.integers(12,25) if arm=='native' else rng.integers(1,7))
            cost=T*3*64*3
            if used+cost>budget:break
            b=torch.tensor([0.,1.,1.]).repeat(64,1);y=torch.tensor([0.,1.,0.]).repeat(64,1)
            x=m.enc(m.inputs(b))
            h=x if arm=='native' else center.repeat(64,1,1)
            if arm=='box':h=h+torch.tensor(rng.uniform(-radius,radius,h.shape),dtype=h.dtype)
            for _ in range(T): h=m.block(h+x)
            z=m.out(h).squeeze(-1);loss=torch.nn.functional.binary_cross_entropy_with_logits(z,y)
            opt.zero_grad(set_to_none=True);loss.backward();torch.nn.utils.clip_grad_norm_(m.parameters(),1.);opt.step();used+=cost;n+=1
            if n%50==0:reports.append((n,used,float(loss.detach())))
        result={'arm':arm,'model_sha256':q['model_sha256'],'work':used,'updates':n,'seconds':time.monotonic()-start,'reports':reports,'results':evaluate(m),'weights':{k:v.detach().numpy().tolist() for k,v in m.state_dict().items()},'H':d['H']}
        results[arm]=result
        print(arm,used,n,{k:v for k,v in result['results'].items() if k in ('3:14','5:18','8:24','16:40','32:72','64:136')},flush=True)
        (p/f'cegar-{arm}.json').write_text(json.dumps(result,indent=2))
