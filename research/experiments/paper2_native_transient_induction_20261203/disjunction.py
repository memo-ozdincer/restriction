from pathlib import Path
import sys,json,time,numpy as np
P=Path(__file__).resolve().parent;A=P.parent/'paper2_automated_certification_20261203';sys.path.insert(0,str(A));import synthesize as b,adder_context as ctx
CAP=128;WIDTH=.10;T=32;K=3

def hull(xs):return np.stack([xs[:,0].min(0),xs[:,1].max(0)])
def dedup(img,cap=CAP):
 # Process boxes by quantized center bins. Hull only within each bin. Never
 # discard an image; every image remains covered (numeric proposal only).
 centers=img.mean(1);group=np.floor(centers/WIDTH).astype('i');_,inv=np.unique(group,return_inverse=True,axis=0);n=inv.max()+1
 lo=np.full((n,img.shape[-1]),np.inf);hi=np.full_like(lo,-np.inf);np.minimum.at(lo,inv,img[:,0]);np.maximum.at(hi,inv,img[:,1]);z=np.stack([lo,hi],1)
 if len(z)>cap:return None,len(z)
 return z,len(z)

def panel(s):
 ctx.K=K;r=json.load(open(A/'adder_context'/f'K3-noise30-{s}.json'));p=P.parent/r['source'];assert b.hashfile(p)==r['source_sha'];w={k:np.array(v) for k,v in json.load(open(p))['weights'].items()};vals,obs,opts,out,N=ctx.grammar_ctx('addition',w);S=w['self'];sp=np.maximum(S,0);sn=np.minimum(S,0);np_=np.maximum(N,0);nn=np.minimum(N,0);keys=list(vals);H=16
 def L(h,p,n):return np.stack([h[:,0]@p+h[:,1]@n,h[:,1]@p+h[:,0]@n],1)
 def F(h,c):return np.tanh(h[:,None,:,:]+c[None,:,:,:])+np.array([[[[-b.EPS],[b.EPS]]]])
 off={k:obs[k]@w['obs']+w['bias'] for k in keys};target={k:np.array(v) for k,v in r['proposal'].items()};zero=np.zeros((1,2,H));cur={k:zero.copy() for k in keys};records=[]
 for t in range(1,T+1):
  selfpart={k:L(h,sp,sn)+off[k] for k,h in cur.items()};near={k:L(h,np_,nn) for k,h in cur.items()};new={};pairs=0
  for k in keys:
   v=selfpart[k];imgs=[]
   for pred in opts[k]:
    z=near[pred[0]] if pred else zero
    pairs+=len(v)*len(z)
    imgs.append(F(v,z).reshape(-1,2,H))
   img=np.concatenate(imgs);z,n=dedup(img)
   if z is None:
    rec=dict(t=t,class_=k,boxes_before=len(cur[k]),images=len(img),clusters=n,global_pairs_sofar=pairs,reason='cap');records.append(rec);print(s,rec,flush=True);return records
   new[k]=z
  cur=new;width=max(float(np.max(z[:,1]-z[:,0])) for z in cur.values());narrow=sum(int(np.max(z[:,1]-z[:,0])<.3) for z in cur.values());nall=sum(map(len,cur.values()));inside=sum(np.all((z[:,0]>=target[k][0])&(z[:,1]<=target[k][1])) for k,z in cur.items());rec=dict(t=t,boxes=nall,max_class=max(map(len,cur.values())),width=width,narrow_classes=narrow,inside_classes=int(inside),pairs=pairs);records.append(rec);print(s,rec,flush=True)
 return records
if __name__=='__main__':
 for s in (1,2):
  records=panel(s);(P/f'disjunction-{s}.json').write_text(json.dumps(dict(stream=s,width=WIDTH,cap=CAP,records=records),indent=2)+'\n')
