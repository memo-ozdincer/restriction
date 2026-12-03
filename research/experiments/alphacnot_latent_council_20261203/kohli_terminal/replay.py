import os,sys,copy,json,math,time
from pathlib import Path
import torch
from torch import nn
SRC=Path('/scratch/memoozd/rrl/ut-published-composition-20261202')
sys.path.insert(0,str(SRC))
import run as baseline
torch.set_num_threads(48);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True)
out=Path(os.environ['OUTPUT'])
w=torch.load(out/'witness.pt',map_location='cpu',weights_only=True)
row=w['row'];j=w['witness']['j'];T=row['T'];B=len(row['y']);K=len(row['actions'][0])
x=torch.tensor(row['x']);mask=torch.tensor(row['mask']);y=torch.tensor(row['y']);a=torch.tensor(row['actions']);adv=torch.tensor(row['adv'])
m,opt,vocab,cfg=baseline.load();m.eval()
def reset():
    m.load_state_dict(w['pre']['m']);opt.load_state_dict(copy.deepcopy(w['pre']['o']));opt.zero_grad(set_to_none=True)
def native(T=T):
    m.num_iterations=T;return m(x,mask).logits[:,-1,:]
def read():
    with torch.no_grad():
        z=baseline.logits_hook(m,T,x[j:j+1],mask[j:j+1])
        return z.softmax(-1)[0,:,y[j]].tolist()
def pieces(z):
    terms=-z.log_softmax(-1).gather(-1,a)*adv/(B*K)
    success=(a[j]==y[j])&(adv[j]>0)
    return dict(success=terms[j,success].sum(),other_same_root=terms[j,~success].sum(),other_roots=terms[:j].sum()+terms[j+1:].sum(),full=terms.sum())
reset();pre=read()
result={'witness':w['witness'],'pre':pre,'recorded_pre':row['pre'][j],'recorded_post':row['post'][j],'replays':{}}
for part in ('success','other_same_root','other_roots','full','zero'):
    reset();z=native();loss=pieces(z)['full' if part=='zero' else part]
    if part=='zero':
        for p in m.parameters():p.grad=torch.zeros_like(p)
    else:loss.backward()
    opt.step();pp=read()
    result['replays'][part]={'probs':pp,'loss':float(loss.detach())}
    if part=='full':
        result['full_replay_max_error']=max(float((v-w['post']['m'][k]).abs().max()) for k,v in m.state_dict().items())
        result['full_replay_hash_matches']=baseline.state_hash(m)==w['witness']['post_hash']
        result['full_replay_probability_error']=max(abs(a-b) for a,b in zip(pp,row['post'][j]))
print('replays',result,flush=True)
# Choose alternate depth from preregistered available pre-correct depths.
eligible=[i for i in range(T-1) if pre[i]>.2];talt=max(eligible,key=lambda i:pre[i]) if eligible else None
result['alternate_depth']=None if talt is None else talt+1
reset()
# Actual shared gradient for each source component, checked against summed virtual copies for full.
z=native();gshared=torch.autograd.grad(pieces(z)['full'],list(m.blocks.parameters()))
# copies per use; non-core parameters remain common.
blocks=nn.ModuleList([copy.deepcopy(m.blocks) for _ in range(T)])
def virtual():
    h=m.dropout(m.token_embedding(x))
    am=(1-mask[:,None,None,:].to(h.dtype))*-10000.
    zs=[]
    for c in blocks:
        for block in c:h=block(h,attention_mask=am)[0]
        zs.append(m.lm_head(m.ln_f(h))[:,-1,:])
    return zs
zv=virtual();result['virtual_forward_max_error']=float((zv[-1]-z).abs().max())
assert result['virtual_forward_max_error']<1e-4
groups=[list(b.parameters()) for b in blocks]
flat=[p for g in groups for p in g]
noncore=[p for n,p in m.named_parameters() if not n.startswith('blocks.')]
params=flat+noncore;N=len(groups[0]);P=len(flat)
def grads(loss):
    return torch.autograd.grad(loss,params,retain_graph=True,allow_unused=True)
def dot(g,h):
    return sum(float(torch.dot(a.flatten(),b.flatten())) for a,b in zip(g,h) if a is not None and b is not None)
sources=pieces(zv[-1]);targets={'native':zv[-1][j].log_softmax(-1)[y[j]]}
if talt is not None:targets['alternate']=zv[talt][j].log_softmax(-1)[y[j]]
result['occurrence']={}
for name,obj in targets.items():
    tw=grads(obj);dd={}
    for part,l in sources.items():
        gg=grads(l)
        # negative loss gradient: positive => increases target log probability to first order
        mat=[[-dot(gg[i*N:(i+1)*N],tw[k*N:(k+1)*N]) for k in range(T)] for i in range(T)]
        nc=-dot(gg[P:],tw[P:])
        dd[part]={'matrix':mat,'diag':sum(mat[i][i] for i in range(T)),'all_core':sum(map(sum,mat)),'noncore':nc,'total':sum(map(sum,mat))+nc}
        if name=='native' and part=='full':
            # virtual shared sum should match actual full loss block gradient
            err=max(float((sum(gg[i*N+k] for i in range(T))-gshared[k]).abs().max()) for k in range(N))
            norm=max(float(v.abs().max()) for v in gshared)
            result['virtual_sum_max_error']=err;result['virtual_sum_relative_to_max_gradient']=err/max(norm,1e-12)
    result['occurrence'][name]=dd
(out/'replay.json').write_text(json.dumps(result,indent=2))
print('finished replay',json.dumps(result),flush=True)
