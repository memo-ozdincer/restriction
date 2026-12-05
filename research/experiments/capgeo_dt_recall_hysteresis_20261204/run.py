import argparse,collections,hashlib,json,pathlib,sys,time
import numpy as np,torch
p=argparse.ArgumentParser();p.add_argument('--mode',required=True,choices=['ordinary','progressive','published']);p.add_argument('--source',type=pathlib.Path,required=True);p.add_argument('--w2',type=pathlib.Path,required=True);p.add_argument('--prior',type=pathlib.Path,required=True);p.add_argument('--out',type=pathlib.Path,required=True);p.add_argument('--threads',type=int,required=True);a=p.parse_args()
sys.path.insert(0,str(a.source));from vendor.dt_net_1d import dt_net_recall_1d
from vendor.easy_to_hard_data import PrefixSumDataset
torch.set_num_threads(a.threads);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);torch.set_float32_matmul_precision('highest')
net=dt_net_recall_1d(400 if a.mode=='published' else 64).eval()
cp=torch.load(a.source/'model_best.pth' if a.mode=='published' else a.w2/f'results/{a.mode}/final.pth',map_location='cpu',weights_only=True)
w={k.removeprefix('module.'):v for k,v in cp['net'].items()} if a.mode=='published' else cp;net.load_state_dict(w,strict=True)
raw=np.load(a.prior/f'results/{a.mode}/raw.npz');ids=raw['w128_ids'];ds=PrefixSumDataset(str(a.source/'data'),num_bits=128,download=False)
X=ds.inputs[ids];Y=ds.targets[ids];assert np.array_equal((X[:,0]>0).numpy(),raw['w128_input_bits'])
data={};summary={};work=collections.Counter();g=torch.Generator().manual_seed(604515);st=time.monotonic()
def project(x):
    work['projection']+=x.size(0)*x.size(2);return net.projection(x)
def forward(h,x):
    work['recurrent']+=x.size(0)*x.size(2);return net.recur_block(torch.cat([h,x],1))
def inspect(h,y):
    work['head']+=h.size(0)*h.size(2);return (net.head(h).argmax(1)!=y).numpy(),h.square().mean(dim=(1,2)).sqrt().numpy()
def trajectory(h,xnew,xold,target,steps,mode='new',ages=()):
    saved={};errors=[];norm=[];dist=[]
    for t in range(steps+1):
        if t:
            if mode=='new':x=xnew
            elif mode=='old':x=xold
            elif mode=='pulse':x=xnew if t==1 else xold
            elif mode=='zero':x=torch.zeros_like(xnew)
            elif mode.startswith('overdrive'):x=xold+int(mode[-1])*(xnew-xold) if t<=8 else xnew
            else:raise ValueError(mode)
            h=forward(h,x)
        err,n=inspect(h,target);errors.append(err);norm.append(n)
        if t in ages:saved[t]=h.clone()
    return np.stack(errors,1),np.stack(norm,1),saved
def record(key,r,n,j):
    data[key+'_errors']=r;data[key+'_norms']=n
    ok=~r.any(-1);last=np.where(ok[:,-1],np.where(~ok,np.arange(ok.shape[1])[None,:],-1).max(1)+1,ok.shape[1])
    summary[key]={'correct_final':int(ok[:,-1].sum()),'first_persistent':last.tolist(),'prefix_errors':int(r[:,:,:j].sum()),'suffix_final_errors':r[:,-1,j:].sum(1).tolist()}
with torch.inference_mode():
    orig,n,state=trajectory(project(X),X,X,Y,256,ages=[16,64,128])
    assert np.array_equal(orig,raw['w128_original_errors']);record('native',orig,n,128)
    for j in (16,64,112):
        xp=X.clone();xp[:,:,j]*=-1
        yp=torch.from_numpy(np.bitwise_xor.accumulate((xp[:,0].numpy()>0).astype(np.int64),axis=1))
        reset,n,_=trajectory(project(xp),xp,X,yp,128);assert np.array_equal(reset,raw[f'w128_j{j}_reset_errors'][:,:129]);record(f'j{j}_cold_new',reset,n,j)
        z,n,_=trajectory(project(xp),xp,X,yp,128,'zero');record(f'j{j}_cold_zero',z,n,j)
        for age in (16,128):
            for mode in ('new','old','pulse','zero'):
                r,n,_=trajectory(state[age],xp,X,yp,128,mode)
                if mode=='new':assert np.array_equal(r,raw[f'w128_j{j}_a{age}_carry_errors'])
                record(f'j{j}_a{age}_{mode}',r,n,j)
            print(a.mode,j,age,[summary[f'j{j}_a{age}_{m}']['correct_final'] for m in ('new','old','pulse','zero')],flush=True)
    if a.mode=='progressive':
        i=list(ids).index(2876);j=64;old=X[i:i+1];new=old.clone();new[:,:,j]*=-1
        target=torch.from_numpy(np.bitwise_xor.accumulate((new[:,0].numpy()>0).astype(np.int64),axis=1))
        for age in (64,128):
            h=state[age][i:i+1]
            assert not inspect(h,Y[i:i+1])[0].any()
            for width in (1,8,32):
                l=j-width//2;r=l+width
                newh=project(new);oldh=project(old)
                base=h[:,:,l:r];delta=newh[:,:,l:r]-base
                rand=torch.randn(delta.shape,generator=g);rand*=delta.norm()/rand.norm()
                for mode,patch in [('new_project',newh[:,:,l:r]),('old_project',oldh[:,:,l:r]),('random',base+rand)]:
                    start=h.clone();start[:,:,l:r]=patch;err,n,_=trajectory(start,new,old,target,128);key=f'witness_a{age}_w{width}_{mode}';record(key,err,n,j);summary[key]['patch_l2']=float((patch-base).norm());print(key,summary[key],flush=True)
            for mode in ('overdrive2','overdrive4'):
                err,n,_=trajectory(h,new,old,target,128,mode);key=f'witness_a{age}_{mode}';record(key,err,n,j);print(key,summary[key],flush=True)
    a.out.mkdir(exist_ok=False);np.savez_compressed(a.out/'raw.npz',**data);(a.out/'summary.json').write_text(json.dumps({'mode':a.mode,'ids':ids.tolist(),'work':dict(work),'wall':time.monotonic()-st,'results':summary},indent=2))
