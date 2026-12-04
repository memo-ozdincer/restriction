import sys,os,json,copy,time,hashlib
from pathlib import Path
import torch
SRC=Path('/scratch/memoozd/rrl/ut-published-composition-20261202')
ORIG=Path('/scratch/memoozd/rrl/kohli-terminal-audit-20261203/sampled')
sys.path.insert(0,str(SRC))
import run as baseline
torch.set_num_threads(48);torch.set_num_interop_threads(1);torch.use_deterministic_algorithms(True);torch.manual_seed(4242)
torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
hist=json.loads((ORIG/'history.json').read_text());summary=json.loads((ORIG/'summary.json').read_text())
m,opt,v,cfg=baseline.load();m.eval()
assert cfg['optimizer_restored'] and all(p.dtype==torch.float32 for p in m.parameters())
assert all(opt.state[p]['exp_avg'].dtype==opt.state[p]['exp_avg_sq'].dtype==torch.float32 for p in m.parameters())
assert all(opt.state[p]['exp_avg'].abs().sum()>0 for p in m.parameters())
assert baseline.state_hash(m)==summary['initial_hash']
max_err=0.
for h in hist:
 if h['i'] in (0,16,32,48):
  torch.save(dict(m=m.state_dict(),o=opt.state_dict(),cfg=cfg,pre=h['i']),f'pre{h["i"]}.pt')
 x,y,mask,act,adv=[torch.tensor(h[k]) for k in ('x','y','mask','actions','adv')]
 opt.zero_grad(set_to_none=True);m.num_iterations=h['T'];z=m(input_ids=x,attention_mask=mask).logits[:,-1,:];loss=-(z.log_softmax(-1).gather(-1,act)*adv).mean()
 max_err=max(max_err,abs(float(loss.detach())-h['loss']));loss.backward();torch.nn.utils.clip_grad_norm_(m.parameters(),float('inf'));opt.step()
result=dict(actual=baseline.state_hash(m),expected=summary['final_hash'],max_loss_error=max_err,cfg=cfg)
Path('replay.json').write_text(json.dumps(result,indent=2))
assert result['actual']==result['expected'] and max_err<1e-7,result
print('authenticated',max_err,flush=True)
