import sys,json,time,hashlib,gzip,platform,subprocess
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
SRC=HERE.parent.parent/'latent_block_schedule_20261202';sys.path.insert(0,str(SRC))
import base_audit as a

def run(w,x,h):
 q=a.linear(w,x[:,:1],'enc');rows=a.linear(w,x[:,1:],'enc');zs=[]
 for _ in range(h):q=a.block(w,q,np.concatenate([q,rows],1));zs.append(a.linear(w,a.norm(w,q[:,0],'final'),'out'))
 logits=np.stack(zs,1);p=a.softmax(logits);return logits.argmax(-1),p

def sums(mask,early,late,pe,pl):
 n=int(mask.sum());k=dict(N=n,both=int((mask&early&late).sum()),early_only=int((mask&early&~late).sum()),late_only=int((mask&~early&late).sum()),neither=int((mask&~early&~late).sum()))
 for label,m in [('early_only',mask&early&~late),('late_only',mask&~early&late),('both',mask&early&late)]:
  k[label+'_mean_early_probability']=float(pe[m].mean()) if m.any() else None;k[label+'_mean_late_probability']=float(pl[m].mean()) if m.any() else None
 return k

def main():
 start=time.time();summ=[];raw=[];banks={}
 for n,h,kind,seed,pairs in [(8,4,'random',229063,[(i,j,1) for i in range(1,4) for j in range(i+1,4)]),(16,40,'long',229064,[(i,i+16,k) for i in (1,4,8,12) for k in (4,8)])]:
  bank=f'{n}-{h}-{kind}';x,f,s,_=a.gen(seed,n,256,kind=='long');y=a.oracle(x,h)
  banks[bank]=dict(x=x.tolist(),y=y.tolist(),sha256=hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest())
  for file in sorted((SRC/'trajectory/results/pointer').glob('*.json')):
   w=a.load_pt(file.with_suffix('.pt'));ref=json.loads(file.read_text())
   for ck in ['t0','t300','t600']:
    assert a.digest(w[ck])==ref['hashes'][ck]
    preds,p=run(w[ck],x,h);rr=dict(bank=bank,file=file.stem,ck=ck,preds=preds.tolist(),correct_probability=np.take_along_axis(p,y[...,None],2)[...,0].tolist());raw.append(rr)
    for i,j,k in pairs:
     i0=i-1;j0=j-1;same=(y[:,i0]==y[:,j0]);assert np.array_equal(y[same,i:i+k],y[same,j:j+k]);e=(preds[:,i:i+k]==y[:,i:i+k]).all(1);l=(preds[:,j:j+k]==y[:,j:j+k]).all(1)
     correct=same&(preds[:,i0]==y[:,i0])&(preds[:,j0]==y[:,j0]);prefix=correct&(preds[:,:j]==y[:,:j]).all(1);pe=p[np.arange(len(x)),i0,y[:,i0]];pl=p[np.arange(len(x)),j0,y[:,j0]]
     r=dict(bank=bank,file=file.stem,ck=ck,earlier=i,later=j,future=k,output_correct_pair=sums(correct,e,l,pe,pl),whole_prefix_correct_pair=sums(prefix,e,l,pe,pl),all_equal_true=sums(same,e,l,pe,pl));summ.append(r)
 print('rows',len(summ),'seconds',time.time()-start);(HERE/'temporal_results.json').write_text(json.dumps({'manifest':dict(git=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),platform=platform.platform(),numpy=np.__version__,source_sha256=hashlib.sha256((SRC/'base_audit.py').read_bytes()).hexdigest(),plan_sha256=hashlib.sha256((HERE/'PLAN.md').read_bytes()).hexdigest(),script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),'summaries':summ},indent=2)+'\n')
 with gzip.GzipFile(HERE/'temporal_raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(banks=banks,raw=raw),separators=(',',':')).encode())
if __name__=='__main__':main()
