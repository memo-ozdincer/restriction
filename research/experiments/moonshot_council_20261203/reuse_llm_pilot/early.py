import argparse,json,time
from pathlib import Path
import torch
from frozen import model_load,fwd,summarize

@torch.no_grad()
def main():
 p=argparse.ArgumentParser();p.add_argument('--artifacts',required=True);p.add_argument('--previous',required=True);p.add_argument('--out',required=True);p.add_argument('--device',default='mps');a=p.parse_args()
 st=time.monotonic();torch.manual_seed(91513);torch.set_num_threads(4);m,vocab=model_load(Path(a.artifacts),a.device)
 prev=json.loads(Path(a.previous).read_text());fam=prev['families'];es=[vocab[f'<e_{i}>'] for i in range(200)];E=m.token_embedding.weight.detach();mean_norm=E[es].norm(dim=-1).mean();result=dict(records=[],device=a.device)
 out=Path(a.out)
 for offset in range(0,len(fam),4):
  cur=fam[offset:offset+4];L=cur[0]['length'];assert all(f['length']==L for f in cur)
  prefixes=[];mids=[];suffixes=[];ys=[];pi=[];fids=[]
  for f in cur:
   for k,(e,seq) in enumerate(zip(f['starts'],f['prefix'])):
    ix=len(prefixes);prefixes.append([e,*seq]);mids.append(f['intermediate'])
    for j,s in enumerate(f['suffix']):
     suffixes.append(s);ys.append(f['target'][j]);pi.append(ix);fids.append([f['id'],k,j])
  ticks=(1,2) if L==4 else (3,4)
  z,h=fwd(m,prefixes,max(ticks),a.device);pre=summarize(z,mids);pi_t=torch.tensor(pi,device=a.device)
  old=next(b for b in prev['batches'] if b['ids']==fids)
  assert all(p==q[:len(p)] for p,q in zip(pre['pred'],old['prefix']['pred']))
  for t in ticks:
   v=h[:,t-1,:];scores=z[:,t-1,:];hard=scores.argmax(-1);soft=scores.softmax(-1)@E
   norm=lambda x:x/(x.norm(dim=-1,keepdim=True)+1e-12)*mean_norm
   variants={'raw':([es[0]]*len(pi),v[pi_t]),'norm_raw':([es[0]]*len(pi),norm(v)[pi_t]),
             'hard':(hard[pi_t].cpu().tolist(),None),'soft':([es[0]]*len(pi),soft[pi_t]),
             'norm_soft':([es[0]]*len(pi),norm(soft)[pi_t])}
   rec=dict(prefix_t=t,suffix_t=16-t,ids=fids,mids=mids,prefix_map=pi,target=ys,
            prefix=dict(pred=pre['pred'],correct_prob=pre['correct_prob']),norm=v.norm(dim=-1).cpu().tolist())
   for name,(starts,inject) in variants.items():
    zz,hh=fwd(m,[[s,*rel] for s,rel in zip(starts,suffixes)],16-t,a.device,inject)
    rec[name]=summarize(zz,ys)
   result['records'].append(rec)
  print('early families',offset,'elapsed',time.monotonic()-st,flush=True);out.write_text(json.dumps(result,separators=(',',':'))+'\n')
 result['seconds']=time.monotonic()-st;out.write_text(json.dumps(result,separators=(',',':'))+'\n')
if __name__=='__main__':main()
