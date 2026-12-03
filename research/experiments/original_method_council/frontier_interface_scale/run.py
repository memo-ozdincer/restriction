import sys,json,gzip,time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;D=P.parent/'frontier_latent';sys.path.insert(0,str(D));import context as c

def norm(q):return np.linalg.norm(q,axis=-1,keepdims=True)
def scale(q,r):return q*(norm(r)/norm(q))
def main():
 t=time.time();old=json.load(gzip.open(D/'raw.json.gz','rt'));rows=[];raw=[];refraw={(z['bank'],z['file'],z['ck']):z for z in old['rows']}
 for key,b in old['banks'].items():
  n,h,cut,mode=key.split('-');n,h,cut=map(int,(n,h,cut));
  if mode=='row':continue
  x,z=np.array(b['x'],np.float32),np.array(b['z'],np.float32);y,q=np.array(b['y']),np.array(b['q']);
  for file in sorted(c.WEIGHTS.glob('*.json')):
   ref=json.loads(file.read_text());ws=c.a.load_pt(file.with_suffix('.pt'))
   for ck in ('t0','t600'):
    if ck=='t0' and file.stem.endswith('-rl'):continue
    w=ws[ck];assert c.a.digest(w)==ref['hashes'][ck];qa,la=c.native(w,x,h);qb,lb=c.native(w,z,h);a,bq=qa[cut],qb[cut];ra=c.a.linear(w,x[:,1:],'enc');rb=c.a.linear(w,z[:,1:],'enc');pa=la.argmax(-1);pb=lb.argmax(-1);oldr=refraw[(key,file.stem,ck)];assert np.array_equal(pa,oldr['a']) and np.array_equal(pb,oldr['b']);both=(pa==y).all(1)&(pb==q).all(1);fail=(pa[:,-1]!=y[:,-1])&(pb[:,-1]!=q[:,-1]);cases={'cross':a,'cross_norm':scale(a,bq),'diag':bq,'diag_norm':scale(bq,a)};pred={k:c.run(w,v,rb,h-cut)[1].argmax(-1) for k,v in cases.items()};assert np.array_equal(pred['cross'],oldr['crossAB']) and np.array_equal(pred['diag'],pb[:,cut:]);dam=both&(pred['cross'][:,-1]!=q[:,-1]);stats={k:dict(damage=int((both&(v[:,-1]!=q[:,-1])).sum()),whole_damage=int((both&~(v==q[:,cut:]).all(1)).sum()),rescue=int((fail&(v[:,-1]==q[:,-1])).sum()),seam_wrong=int((both&(c.logits(w,cases[k]).argmax(-1)!=q[:,cut-1])).sum())) for k,v in pred.items()};persist=dam&(pred['cross_norm'][:,-1]!=q[:,-1])&(pred['diag_norm'][:,-1]==q[:,-1]);row=dict(bank=key,file=file.stem,ck=ck,both=int(both.sum()),fail=int(fail.sum()),cases=stats,persistent_direction=int(persist.sum()),persistent_indices=np.flatnonzero(persist).tolist(),original_damage_indices=np.flatnonzero(dam).tolist());rows.append(row);raw.append(dict(bank=key,file=file.stem,ck=ck,pred={k:v.tolist() for k,v in pred.items()},norm_a=norm(a).ravel().tolist(),norm_b=norm(bq).ravel().tolist()));
 (P/'results.json').write_text(json.dumps(dict(wall_seconds=time.time()-t,rows=rows),indent=2));
 with gzip.GzipFile(P/'raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(raw,separators=(',',':')).encode())
if __name__=='__main__':main()
