import sys,json,time,hashlib,gzip,itertools,platform,subprocess
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
SRC=HERE.parent.parent/'latent_block_schedule_20261202'
sys.path.insert(0,str(SRC))
import base_audit as a
N=128

def hasharr(*args):return hashlib.sha256(b''.join(x.tobytes() for x in args)).hexdigest()
def make(n,h,c,kind,seed):
 rng=np.random.default_rng(seed);done={'future':[],'irrelevant':[]};tries=0
 while min(map(len,done.values()))<N:
  x,f,s,_=a.gen(int(rng.integers(2**30)),n,1,kind=='long');x=x[0];f=f[0];s=int(s[0]);y=a.oracle(x[None],h)[0]
  # classify candidate swaps by independently computing path in explicit dict
  key=x[1:,:16].argmax(1);v=x[1:,16:32].argmax(1);candidates={k:[] for k in done}
  for i,j in itertools.combinations(range(n),2):
   d=f.copy();d[key[i]],d[key[j]]=d[key[j]],d[key[i]]
   path=[];cur=s
   for k in range(h):cur=int(d[cur]);path.append(cur)
   path=np.array(path)
   if not np.array_equal(path[:c],y[:c]):continue
   lab='future' if path[-1]!=y[-1] else 'irrelevant' if np.array_equal(path,y) else None
   if lab:candidates[lab].append((i,j,path))
  for k,cs in candidates.items():
   if len(done[k])>=N or not cs:continue
   i,j,yp=cs[int(rng.integers(len(cs)))];z=x.copy();z[[i+1,j+1],16:32]=z[[j+1,i+1],16:32];assert np.array_equal(a.oracle(z[None],h)[0],yp)
   done[k].append((x,z,y,yp))
  tries+=1
 return {k:[np.stack(v) for v in zip(*ls)] for k,ls in done.items()},tries

def step(w,q,rows):return a.block(w,q,np.concatenate([q,rows],1))
def decode(w,q):return a.linear(w,a.norm(w,q[:,0],'final'),'out').argmax(-1)
def rollout(w,x,h):
 q=a.linear(w,x[:,:1],'enc');rows=a.linear(w,x[:,1:],'enc');qs=[q];ps=[]
 for _ in range(h):q=step(w,q,rows);qs.append(q);ps.append(decode(w,q))
 return qs,rows,np.stack(ps,1)
def cross(w,don,rec,c,h):
 q=don[0][c];p=[don[2][:,i] for i in range(c)]
 for _ in range(c,h):q=step(w,q,rec[1]);p.append(decode(w,q))
 return np.stack(p,1)

def ints(q):return int(q.sum())

def evaluate(w,x,z,y,yp,c,h):
 da=rollout(w,x,h);db=rollout(w,z,h);pa,pb=da[2],db[2]
 assert np.array_equal(cross(w,da,da,c,h),pa)
 assert np.array_equal(cross(w,db,db,c,h),pb)
 ab=cross(w,da,db,c,h);ba=cross(w,db,da,c,h)
 both=(pa[:,-1]==y[:,-1])&(pb[:,-1]==yp[:,-1])
 shared=(pa[:,:c]==y[:,:c]).all(1)&(pb[:,:c]==yp[:,:c]).all(1)
 out={}
 for name,mask in [('all',np.ones(len(pa),bool)),('both_final_correct',both),('both_prefix_and_final_correct',both&shared)]:
  out[name]={'denom':ints(mask),'direction_ab_correct':ints(mask&(ab[:,-1]==yp[:,-1])),'direction_ba_correct':ints(mask&(ba[:,-1]==y[:,-1])),'ab_donor':ints(mask&(ab[:,-1]==y[:,-1])),'ba_donor':ints(mask&(ba[:,-1]==yp[:,-1])),'ab_neither':ints(mask&(ab[:,-1]!=y[:,-1])&(ab[:,-1]!=yp[:,-1])),'ba_neither':ints(mask&(ba[:,-1]!=y[:,-1])&(ba[:,-1]!=yp[:,-1]))}
 # Row ordering sanity control uses same donor q and reordered recipient input rows.
 zr=x.copy();zr[:,1:]=zr[:,1:][:,::-1]; dr=rollout(w,zr,h)
 out['row_reversal_native_mismatch']=ints((dr[2]!=pa).any(1));out['row_reversal_cross_mismatch']=ints((cross(w,da,dr,c,h)!=pa).any(1));out['native_a_correct']=ints(pa[:,-1]==y[:,-1]);out['native_b_correct']=ints(pb[:,-1]==yp[:,-1]);return out,{k:v.tolist() for k,v in [('a',pa),('b',pb),('ab',ab),('ba',ba)]}

def main():
 t=time.time();summ=[];raw=[];banks={}
 for n,h,c,kind,seed in [(8,4,2,'random',229061),(16,11,5,'long',229062)]:
  data,tries=make(n,h,c,kind,seed)
  for pt,(x,z,y,yp) in data.items():
   bank=f'{n}-{h}-{c}-{pt}';banks[bank]={'tries':tries,'x':x.tolist(),'z':z.tolist(),'y':y.tolist(),'yp':yp.tolist(),'sha256':hasharr(x,z,y,yp)}
   for file in sorted((SRC/'trajectory/results/pointer').glob('*.json')):
    ref=json.loads(file.read_text());w=a.load_pt(file.with_suffix('.pt'))
    for ck in ['t0','t300','t600']:
     assert a.digest(w[ck])==ref['hashes'][ck]
     # use fixed 4 chunks to match prior path audit numerical regime
     result,trace=evaluate(w[ck],x,z,y,yp,c,h)
     s=dict(bank=bank,file=file.stem,checkpoint=ck,**result);summ.append(s);raw.append(dict(bank=bank,file=file.stem,checkpoint=ck,**trace))
     print(bank,file.stem,ck,result['both_prefix_and_final_correct'],flush=True)
 manifest={'git':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'seconds':time.time()-t,'platform':platform.platform(),'numpy':np.__version__,'plan_sha256':hashlib.sha256((HERE/'PLAN.md').read_bytes()).hexdigest(),'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'source_sha256':hashlib.sha256((SRC/'base_audit.py').read_bytes()).hexdigest(),'source_weights_sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted((SRC/'trajectory/results/pointer').glob('*.pt'))}}
 (HERE/'results.json').write_text(json.dumps(dict(manifest=manifest,summaries=summ),indent=2)+'\n')
 with gzip.GzipFile(HERE/'raw.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(banks=banks,raw=raw),separators=(',',':')).encode())
 print('done',len(summ),time.time()-t)
if __name__=='__main__':main()
