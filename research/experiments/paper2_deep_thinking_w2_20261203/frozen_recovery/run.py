import argparse,hashlib,json,pathlib,sys,time
import numpy as np
import torch
P=pathlib.Path(__file__).resolve().parent
# Frozen remote has byte-identical original vendor code.
ap=argparse.ArgumentParser();ap.add_argument('--source',type=pathlib.Path,required=True);ap.add_argument('--mode',choices=('frozen','clean','noise'),required=True);ap.add_argument('--out',type=pathlib.Path,required=True);a=ap.parse_args()
sys.path.insert(0,str(a.source))
from vendor.dt_net_1d import dt_net_recall_1d
from vendor.easy_to_hard_data import PrefixSumDataset
torch.set_num_threads(64);torch.set_num_interop_threads(1)
def digest(*xs):
    return hashlib.sha256(b''.join(x.detach().cpu().numpy().tobytes() for x in xs)).hexdigest()
def forward(net,x,h):return net.recur_block(torch.cat([h,x],dim=1))
def readout(net,h,y):
    z=net.head(h); pred=z.argmax(1)
    margin=z.gather(1,y[:,None,:]).squeeze(1)-z.gather(1,(1-y)[:,None,:]).squeeze(1)
    return (pred!=y).sum(1),margin.amin(1)
def run():
    st=time.monotonic()
    net=dt_net_recall_1d(400).eval()
    if a.mode=='frozen':
        cp=torch.load(a.source/'model_best.pth',map_location='cpu',weights_only=True)
        w={k.removeprefix('module.'):v for k,v in cp['net'].items()}
    else:w=torch.load(a.source/f'results/train-{a.mode}.pth',map_location='cpu',weights_only=True)
    net.load_state_dict(w,strict=True);assert all(p.dtype==torch.float32 for p in net.parameters())
    ds=PrefixSumDataset(str(a.source/'data'),num_bits=512,download=False)
    assert np.array_equal(ds.targets.numpy(),np.bitwise_xor.accumulate((ds.inputs[:,0].numpy()>0).astype(np.int64),axis=1))
    old=json.loads((a.source/'results/frozen-512.json').read_text())['ids']
    pool=torch.randperm(len(ds),generator=torch.Generator().manual_seed(51952)).tolist()
    ids=torch.tensor([x for x in pool if x not in set(old)][:32])
    X=ds.inputs[ids];Y=ds.targets[ids]
    rng=torch.Generator().manual_seed(51953)
    arms=[('relative',v) for v in (0.,.05,.2,.5,1.,2.)]+[('absolute',.025),('absolute',.05)]
    result=dict(mode=a.mode,weights=digest(*net.state_dict().values()),bank_hash=digest(X,Y,ids),ids=ids.tolist(),source='official data',N=len(ids),boundary=237,followup=64,arm_order=[list(k) for k in arms],pre_errors=[],pre_margins=[],state_rms=[],direction_hashes=[],arms={f'{k}-{v}':[] for k,v in arms})
    with torch.inference_mode():
        for i in range(0,len(X),8):
            x,y=X[i:i+8],Y[i:i+8];h=net.projection(x)
            for _ in range(237):h=forward(net,x,h)
            e,m=readout(net,h,y);result['pre_errors']+=e.tolist();result['pre_margins']+=m.tolist()
            rms=h.square().mean((1,2),keepdim=True).sqrt();result['state_rms']+=rms.flatten().tolist()
            direction=torch.randn(h.shape,generator=rng)
            direction=direction/direction.square().mean((1,2),keepdim=True).sqrt()
            result['direction_hashes'].append(digest(direction))
            for k,v in arms:
                alpha=(rms*v if k=='relative' else float(v))
                delta=alpha*direction;h2=h+delta
                actual=(h2-h).square().mean((1,2),keepdim=True).sqrt()
                error=[];marg=[]
                for t in range(65):
                    if t:h2=forward(net,x,h2)
                    e,m=readout(net,h2,y);error.append(e.tolist())
                    if t in (0,1,4,16,64):marg.append(m.tolist())
                er=np.asarray(error).T.tolist();mr=np.asarray(marg).T.tolist()
                result['arms'][f'{k}-{v}'].extend(dict(case=i+j,errors=er[j],margins=[float(z) for z in mr[j]],absolute_rms=float(actual.flatten()[j]),relative_l2=float((actual/rms).flatten()[j])) for j in range(len(x)))
            print(a.mode,'cases',i+len(x),'seconds',time.monotonic()-st,flush=True)
    result['wall']=time.monotonic()-st;result['recurrent_node_ticks']=len(X)*512*(237+len(arms)*64);result['head_node_ticks']=len(X)*512*(1+len(arms)*65)
    a.out.write_text(json.dumps(result,separators=(',',':'))+'\n')
run()
