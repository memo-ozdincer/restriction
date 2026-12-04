from trace import *
from collections import deque
def run(s,inflate):
 p,w=load(s);F=setup(w);tags=[(0,1,0,0),(1,0,0,0)];src=(0,0,1,0)
 source=trace(F,None,src);boxes=[source];labels=[()];children={};groups={0:[],1:[]};q=deque([0]);records=[];edges=0;start=time.monotonic();failure=None
 while q:
  j=q.popleft();cur=boxes[j];children[j]=[]
  for i in range(2):
   z=trace(F,cur,tags[i]);m=margin(w,z[-1])
   if m<=0:
    failure=dict(kind='readout',word=labels[j]+(i,),terminal_margin=m,parent_span=float((cur[:,1]-cur[:,0]).max()),image_span=float((z[:,1]-z[:,0]).max()))
    break
   # Search inexpensive final-center distance, then verify complete temporal inclusion.
   cand=groups[i];best=None
   for k in cand:
    if contains(boxes[k][-1],z[-1]) and contains(boxes[k],z):best=k;break
   if best is None:
    if len(boxes)>=4096:failure=dict(kind='mode_cap',word=labels[j]+(i,),modes=len(boxes));break
    c=z.mean(1);rad=(z[:,1]-z[:,0])/2
    rr=inflate*rad+1e-7;zz=np.clip(np.stack([c-rr,c+rr],1),-R,R);zz[0]=0
    mm=margin(w,zz[-1])
    if mm<=0:failure=dict(kind='inflated_readout',word=labels[j]+(i,),terminal_margin=mm);break
    best=len(boxes);boxes.append(zz);labels.append(labels[j]+(i,));groups[i].append(best);q.append(best)
   children[j].append(best);edges+=1
  if failure:break
  if j%128==0:print(s,inflate,'edge',edges,'modes',len(boxes),'pending',len(q),flush=True)
 ret=dict(stream=s,inflate=inflate,modes=len(boxes),edges=edges,failure=failure,seconds=time.monotonic()-start,max_word=max(map(len,labels)),candidate=not failure)
 print(ret,flush=True);(P/f'disj-{s}-{inflate}.json').write_text(json.dumps(ret,indent=2)+'\n')
 if not failure:np.savez_compressed(P/f'disj-{s}-{inflate}.npz',boxes=boxes,children=list(children.values()),labels=np.array([''.join(map(str,x)) for x in labels]))
if __name__=='__main__':
 for a in (1.1,1.5):run(2,a)
