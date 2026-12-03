import argparse,json,gzip,time,hashlib
from pathlib import Path
import numpy as np
import baseline as b
P=Path(__file__).resolve().parent
def sha(w):return hashlib.sha256(b''.join(x.tobytes() for x in w)).hexdigest()
def main():
 a=argparse.ArgumentParser();a.add_argument('--mode',choices=['continue','reset-all','pristine','freeze','reset-freeze'],required=True);a.add_argument('--out',type=Path,required=True);args=a.parse_args()
 out=args.out;out.mkdir(exist_ok=True,parents=True);start=time.time()
 src=np.load(P/'checkpoint-1024.npz');base=np.load(P/'checkpoint-0.npz');m=b.Policy(42);m.w=[src[f'w{i}'].copy() for i in range(4)];source_sha=sha(m.w)
 if args.mode=='pristine':m.w=[base[f'w{i}'].copy() for i in range(4)]
 elif args.mode.startswith('reset'):m.w[2:]=[base[f'w{i}'].copy() for i in (2,3)]
 core=[m.w[i].copy() for i in (0,1)];init=sha(m.w)
 roots=json.loads((P/'roots.json').read_text());train=[b.parse(s) for s in roots['train']];held=[b.parse(s) for s in roots['heldout']]
 old=json.loads((P/'old_results.json').read_text());q0=np.asarray(old['checkpoints']['1024']['q']);starve=q0<.001;assert starve.sum()==37
 bench=[(s,int(v),b.parse(s)) for s,v in (x.split() for x in (P/'Test_L3_R1.txt').read_text().splitlines())]
 official=[q for s,v,q in bench if v>0 and not any(b.win(q[0]|b.mv(q[1],c)) for c in b.legal(q[1]))];assert len(official)==327
 trainset=set(train);assert not trainset&set(held) and not trainset&set(official) and not trainset&{b.mirror(s) for s in held+official}
 rng=np.random.default_rng(647799);ix=rng.integers(len(train),size=(512,32));rs=rng.integers(2**32,size=512,dtype=np.uint64)
 history=[];traces=[]
 for t in range(512):
  rr=[train[i] for i in ix[t]];record=t in (0,15,63,127,255,511)
  y,ss,aa,ii,calls,tr=b.roll(m,rr,16,np.random.default_rng(int(rs[t])),record)
  g=y.reshape(32,16);adv=(g-g.mean(1,keepdims=True))/(g.std(1,keepdims=True)+1e-8);m.update(ss,aa,adv.ravel()[ii])
  if args.mode in ('freeze','reset-freeze'):m.w[0]=core[0].copy();m.w[1]=core[1].copy()
  history.append(dict(t=t,wins=int(y.sum()),mixed=int(((g.sum(1)>0)&(g.sum(1)<16)).sum()),calls=calls))
  if record:traces.append(dict(t=t,root_sequences=[roots['train'][i] for i in ix[t]],outcomes=g.tolist(),moves=tr))
  if (t+1)%128==0:print(args.mode,t+1,'wins',sum(x['wins'] for x in history[-128:]),'mixed',sum(x['mixed'] for x in history[-128:]),flush=True)
 if args.mode in ('freeze','reset-freeze'):assert sha(m.w[:2])==sha(core)
 ex=b.Exact(m.probs);q=np.array([ex.q(s,True,0) for s in held]);bo=np.array([ex.q(s,True,0) for s in official]);mi=np.array([ex.q(b.mirror(s),True,0) for s in held])
 tac=b.Exact(b.tactical);tq=np.array([tac.q(s,True,0) for s in held]);assert abs(tq.mean()-old['held_tactical'])<1e-6
 def met(x):return dict(mean=float(x.mean()),below001=int((x<.001).sum()),below01=int((x<.01).sum()))
 rep=dict(mode=args.mode,init_sha=init,source_sha=source_sha,core_sha=sha(m.w[:2]),final_sha=sha(m.w),root_uniform_sha=hashlib.sha256(ix.tobytes()+rs.tobytes()).hexdigest(),steps=512,proposals=512*32*16,calls=sum(x['calls'] for x in history),heldout=met(q),starved=met(q[starve]),nonstarved=met(q[~starve]),official=met(bo),mirror=met(mi),source_held=met(q0),source_starved=met(q0[starve]),source_nonstarved=met(q0[~starve]),tactical_held=met(tq),tactical_starved=met(tq[starve]),runtime=time.time()-start)
 (out/'report.json').write_text(json.dumps(rep,indent=2)+'\n');(out/'history.json').write_text(json.dumps(history,indent=2)+'\n');np.savez_compressed(out/'raw.npz',q=q,bo=bo,mi=mi,tq=tq,source_q=q0,starve=starve,indices=ix,rng=rs);m.save(out/'model.npz')
 with gzip.GzipFile(out/'traces.json.gz','wb',mtime=0) as f:f.write(json.dumps(traces,separators=(',',':')).encode())
 print('FINAL',rep,flush=True)
if __name__=='__main__':main()
