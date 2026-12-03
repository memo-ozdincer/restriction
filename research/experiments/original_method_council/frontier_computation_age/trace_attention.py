from run import *
from tapes import inverse,A,B
from scipy.special import erf

def inspect_block(w,q,rows):
 kv=np.concatenate((q,rows),1);D=q.shape[-1];H=a.HEADS
 def shape(z):return z.reshape(len(z),z.shape[1],H,D//H).transpose(0,2,1,3)
 qq=shape(a.linear(w,a.norm(w,q,'block.norm'),'block.q'));k=shape(a.linear(w,a.norm(w,kv,'block.norm'),'block.k'));v=shape(a.linear(w,a.norm(w,kv,'block.norm'),'block.v'));p=a.softmax(qq@k.swapaxes(-1,-2)/np.float32(np.sqrt(D//H)));att=(p@v).transpose(0,2,1,3).reshape(q.shape);u=a.linear(w,att,'block.proj');h=q+u;ff=a.linear(w,a.norm(w,h,'block.norm2'),'block.ff.0');ff=ff*.5*(1+erf(ff/np.float32(np.sqrt(2))));f=a.linear(w,ff,'block.ff.2');out=h+f;assert np.array_equal(out,a.block(w,q,kv));return out,p,u,f

def go(w,x,z,truth,mode,cut,L,tape=''):
 q=a.linear(w,x[:,:1],'enc');r=a.linear(w,x[:,1:],'enc');rr=a.linear(w,z[:,1:],'enc');rec=[];keys=x[0,1:,:16].argmax(1);cur=int(x[0,0,:16].argmax())
 for t,k in enumerate(truth):
  change=cut<=t<cut+L and (mode=='fixed' or mode=='tape' and tape[t-cut]=='-');rows=rr if change else r;old=q.copy();q,p,u,f=inspect_block(w,q,rows);logit=a.linear(w,a.norm(w,q[:,0],'final'),'out')[0];row=int(np.flatnonzero(keys==cur)[0])+1
  rec.append(dict(tick=t+1,true_cur=cur,true_next=k,pred=int(logit.argmax()),query_norm=float(np.linalg.norm(old)),post_norm=float(np.linalg.norm(q)),update_norm=float(np.linalg.norm(q-old)),attention_delta_norm=float(np.linalg.norm(u)),ff_delta_norm=float(np.linalg.norm(f)),head_current=p[0,:,0,row].tolist(),head_self=p[0,:,0,0].tolist(),attention=p[0,:,0].tolist(),logits=logit.tolist()));cur=k
 return rec

def main():
 x,y=aa.bank(8,4,'long',N,6);p=S/'trajectory/results/pointer/43-ce.json';w=a.load_pt(p.with_suffix('.pt'))['t600'];assert a.digest(w)==json.loads(p.read_text())['hashes']['t600'];out=[];raw1=json.load(gzip.open(P/'traces.json.gz','rt'));raw2=json.load(gzip.open(P/'tape_traces.json.gz','rt'));base=next(z for z in raw1['banks'] if z['bank']=='8-4-1');bt=next(z for z in raw2['banks'] if z['bank']=='8-4-1');r1=next(z['pred'] for z in raw1['rows'] if z['bank']=='8-4-1' and z['file']=='43-ce' and z['tick']==600);r2=next(z['pred'] for z in raw2['rows'] if z['bank']=='8-4-1' and z['file']=='43-ce' and z['tick']==600)
 for j,rows in [(0,[(k,mode,L,'',base['truth'][k][0],r1[k][0]) for k,mode,L in [('base','base',0),('cycle','cycle',8),('fixed-8','fixed',8),('fixed-16','fixed',16)]]),(7,[(k,'tape',16,t,bt['truth'][k][7],r2[k][7]) for k,t in [('A',A),('B',B)]])]:
  xx=x[j:j+1];zz=fixed(xx,y[j:j+1,0]) if j==0 else inverse(xx)
  for label,mode,L,tape,truth_,expected in rows:
   rec=go(w,xx,zz,truth_,mode,1,L,tape);assert [x['pred'] for x in rec]==expected;out.append(dict(case=j,mode=label,records=rec))
 (P/'individual_attention.json').write_text(json.dumps(out,indent=2))
 for r in out:
  print('case',r['case'],r['mode']);
  for q in r['records'][-4:]:print(q['tick'],q['true_cur'],q['true_next'],q['pred'],round(q['query_norm'],1),round(q['update_norm'],1),[round(a,2) for a in q['head_current']],[round(a,2) for a in q['head_self']])
if __name__=='__main__':main()
