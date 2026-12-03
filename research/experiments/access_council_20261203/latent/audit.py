import argparse,json,math
from pathlib import Path
import numpy as np,torch
from torch.nn import functional as F
import tree
from model_source import Model,HEADS,sh
def merge(m,qh,vh,key):
 block=m.block;B,N,D=qh.shape;a=block.n1(qh);v=block.n1(vh);ks=block.nk(key)
 def s(x):return x.reshape(B,N,HEADS,D//HEADS).transpose(1,2)
 q,k,v=s(block.q(a)),s(block.k(ks)),s(block.v(v));score=q@k.transpose(2,3)/math.sqrt(D//HEADS)
 o=F.scaled_dot_product_attention(q,k,v).transpose(1,2).reshape(B,N,D)
 h=qh+block.o(o);return h+block.ff(block.n2(h)),score[:,3]
@torch.no_grad()
def audit(m,n,L,B,kind,seed):
 ids,f,y,a=tree.gen(9112000+n*100+L,64,n,L);ids,f,y,a=ids[:B],f[:B],y[:B],a[:B];x=torch.from_numpy(a);keybits=x[:,0,:,:10];key=m.key(keybits);groups,root,intervals=tree.schedule(L,kind,seed)
 hidden={i:m.e(x[:,i]) for i in range(L)};truth={i:f[:,i].copy() for i in range(L)};p={i:tree.read(m,hidden[i],key).argmax(-1).numpy() for i in range(L)}
 records=[];witness=[];raw={}
 def fresh(pred):return m.e(torch.cat((keybits,keybits.gather(1,torch.from_numpy(pred)[...,None].expand(-1,-1,10))),-1))
 for group in groups:
  for q,v,k in group:
   expect=np.take_along_axis(truth[v],truth[q],1);truth[k]=expect
   h,sc=merge(m,hidden[q],hidden[v],key);z=tree.read(m,h,key);pred=z.argmax(-1).numpy();idx=sc.argmax(-1).numpy();hidden[k]=h;p[k]=pred
   qok=(p[q]==truth[q]).all(1);vok=(p[v]==truth[v]).all(1);childok=qok&vok;ok=(pred==expect).all(1);bad=childok&~ok
   rec=dict(node=k,interval=intervals[k],qsize=intervals[q][1]-intervals[q][0],vsize=intervals[v][1]-intervals[v][0],query_exact=int(qok.sum()),value_exact=int(vok.sum()),eligible=int(childok.sum()),local_fail=int(bad.sum()),parent_exact=int(ok.sum()),head_exact=int((idx==truth[q]).all(1).sum()),head_eligible=int(((idx==truth[q]).all(1)&childok).sum()),query_norm=float(hidden[q].norm(dim=-1).mean()),value_norm=float(hidden[v].norm(dim=-1).mean()))
   if bad.any():
    roles={}
    for a1,qh in [('raw',hidden[q]),('fresh',fresh(p[q]))]:
     for b1,vh in [('raw',hidden[v]),('fresh',fresh(p[v]))]:
      hh,s=merge(m,qh,vh,key);pp=tree.read(m,hh,key).argmax(-1).numpy();qq=s.argmax(-1).numpy()
      roles[a1+'_'+b1]=dict(solved=int(((pp==expect).all(1)&bad).sum()),head_correct=int(((qq==truth[q]).all(1)&bad).sum()))
      raw[f'{k}_{a1}_{b1}_pred']=pp
    rec['roles']=roles
    if len(witness)<3:
     case=int(np.flatnonzero(bad)[0]);witness.append(dict(k=k,case=case,truth_q=truth[q][case].tolist(),own_q=p[q][case].tolist(),truth_v=truth[v][case].tolist(),own_v=p[v][case].tolist(),truth=expect[case].tolist(),pred=pred[case].tolist(),head=idx[case].tolist(),wrong_rows=int((pred[case]!=expect[case]).sum()),roles=roles))
   records.append(rec);raw[f'{k}_pred']=pred;raw[f'{k}_truth']=expect;raw[f'{k}_head']=idx
 return dict(n=n,L=L,B=B,kind=kind,seed=seed,root=root,root_exact=int((p[root]==y).all(1).sum()),records=records,witness=witness),dict(ids=ids,f=f,y=y,**raw)
def main():
 p=argparse.ArgumentParser();p.add_argument('--checkpoint',required=True);p.add_argument('--out',required=True,type=Path);q=p.parse_args();q.out.mkdir(parents=True,exist_ok=True);torch.set_num_threads(2)
 ck=torch.load(q.checkpoint,weights_only=True,map_location='cpu');m=Model('static-key');m.load_state_dict(ck['model']);m.eval();assert sh(m)==ck['hash'];r=[]
 for kind,seed in [('left',0),('balanced',0),('right',0),('random',91822),('random',91823)]:
  rec,raw=audit(m,64,64,16,kind,seed);name=f'{kind}_{seed}';r.append(rec);np.savez_compressed(q.out/f'{name}.npz',**raw);print(name,rec['root_exact'],sum(v['local_fail'] for v in rec['records']),flush=True)
 (q.out/'report.json').write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':main()
