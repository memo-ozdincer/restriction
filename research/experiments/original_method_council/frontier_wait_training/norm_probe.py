from pathlib import Path
import sys,gzip,json,time
import numpy as np
P=Path(__file__).resolve().parent; SRC=P.parent.parent/'latent_block_schedule_20261202';sys.path.insert(0,str(SRC));import base_audit as a
C=16; MS=('initial','ordinary','irrelevant','wait');BANKS=('long-8-1-8-wait','long-8-3-8-wait','long-16-1-8-wait')
def norm(q):return np.linalg.norm(q,axis=-1,keepdims=True)
def decode(w,q):return a.linear(w,a.norm(w,q[:,0],'final'),'out').argmax(-1)
def step(w,q,rows):return a.block(w,q,np.concatenate((q,rows),1))
def state(w,r,key):
 y=np.array(r['truth']);N,T=y.shape;n=len(r['rowkeys'][0]);x=np.zeros((N,n+1,2*C+1),np.float32);x[np.arange(N),0,r['xkeys']]=1;x[:,0,-1]=1;x[np.arange(N)[:,None],np.arange(1,n+1),r['rowkeys']]=1;z=x.copy();x[np.arange(N)[:,None],np.arange(1,n+1),C+np.array(r['rowvals'])]=1;z[np.arange(N)[:,None],np.arange(1,n+1),C+np.array(r['editvals'])]=1
 cut,L=map(int,key.split('-')[2:4]);q=a.linear(w,x[:,:1],'enc');rr=a.linear(w,x[:,1:],'enc');ss=a.linear(w,z[:,1:],'enc');pred=[];nodes=[q.copy()];cur=np.array(r['xkeys']); oracle=[]
 for t in range(T):
  rows=ss if cut<=t<cut+L else rr; table=z if cut<=t<cut+L else x; f=np.full((N,C),-1,int);f[np.arange(N)[:,None],table[:,1:,:C].argmax(-1)]=table[:,1:,C:2*C].argmax(-1);cur=f[np.arange(N),cur];oracle.append(cur.copy());q=step(w,q,rows);nodes.append(q.copy());pred.append(decode(w,q))
 assert np.array_equal(np.stack(oracle,1),y);pred=np.stack(pred,1);assert np.array_equal(pred,np.array(r['pred']));return dict(y=y,pred=pred,nodes=nodes,rr=rr,cut=cut,L=L,ratio=norm(nodes[cut+L])/norm(nodes[cut]),w=w)
def suffix(w,q,r,T):
 out=[];update=[];mags=[]
 for _ in range(T):
  v=step(w,q,r);out.append(decode(w,v));update.append((norm(v-q)/norm(q))[:,0,0]);mags.append(norm(v)[:,0,0]);q=v
 return np.stack(out,1),np.stack(update,1),np.stack(mags,1)
def run(d,other):
 q=d['nodes'][d['cut']+d['L']];b=d['nodes'][d['cut']];w=d['w'];T=d['y'].shape[1]-d['cut']-d['L'];rr=d['rr'];cases={'identity':q,'pre_norm':q*(norm(b)/norm(q))}
 for key,e in other.items():cases['ratio_'+key]=q*((e['ratio']*norm(b))/norm(q))
 out={}
 for k,v in cases.items():p,u,m=suffix(w,v,rr,T);out[k]=dict(pred=p,relative_updates=u,norm_before=norm(v)[:,0,0],norm_after=m,release=decode(w,v))
 assert np.array_equal(out['identity']['pred'],d['pred'][:,d['cut']+d['L']:]);return out

def main():
 ts=time.time();rows=[];raw=[]
 for seed in (42,43,44):
  inputs={};ws={}
  for mode in MS:
   p=P/'out'/f'{seed}-{mode}';r=json.load(gzip.open(str(p)+'-raw.json.gz','rt'));inputs[mode]=r if mode=='initial' else r['eval'];ws[mode]=a.load_pt(SRC/'inputs'/f'prefix-static-{seed}-ce.pt')['model'] if mode=='initial' else a.load_pt(p.with_suffix('.pt'))
  for bank in BANKS:
   ds={k:state(ws[k],r[bank],bank) for k,r in inputs.items()};cut,L=ds['initial']['cut'],ds['initial']['L'];y=ds['initial']['y'];assert all(np.array_equal(v['y'],y) for v in ds.values());correct=np.stack([v['pred']==y for v in ds.values()]);scope=correct[:,:,cut+L-1].all(0);strict=correct[:,:,:cut+L].all((0,2));true=y[:,cut+L:];truth_release=y[:,cut+L-1];stats={};rout={}
   for mode,d in ds.items():
    v=run(d,ds);nh=np.stack([norm(q)[:,0,0] for q in d['nodes']],1);du=np.stack([(norm(d['nodes'][i+1]-d['nodes'][i])/norm(d['nodes'][i]))[:,0,0] for i in range(len(d['nodes'])-1)],1);stats[mode]=dict(pre_norm=float(nh[scope,cut].mean()),release_norm=float(nh[scope,cut+L].mean()),norm_growth=float(d['ratio'][scope].mean()),first_release_relupdate=float(du[scope,cut+L].mean()),cases={k:dict(success=int((scope&(z['pred']==true).all(1)).sum()),strict_success=int((strict&(z['pred']==true).all(1)).sum()),seam_wrong=int((scope&(z['release']!=truth_release)).sum()),norm=float(z['norm_before'][scope].mean()),first_update=float(z['relative_updates'][scope,0].mean())) for k,z in v.items()});rout[mode]=dict(norms=nh.tolist(),relative_updates=du.tolist(),cases={k:{j:z.tolist() for j,z in z.items()} for k,z in v.items()})
   rows.append(dict(seed=seed,bank=bank,scope=int(scope.sum()),strict=int(strict.sum()),stats=stats));raw.append(dict(seed=seed,bank=bank,scope=np.flatnonzero(scope).tolist(),strict=np.flatnonzero(strict).tolist(),truth=true.tolist(),stats=rout));print(seed,bank,int(scope.sum()),[(k,round(z['norm_growth'],2),{q:v['success'] for q,v in z['cases'].items()}) for k,z in stats.items()],flush=True)
 (P/'norm_probe.json').write_text(json.dumps(dict(seconds=time.time()-ts,rows=rows),indent=2));
 with gzip.GzipFile(P/'norm_probe_raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(raw,separators=(',',':')).encode())
if __name__=='__main__':main()
