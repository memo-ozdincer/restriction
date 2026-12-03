import argparse,json,time,random,re,hashlib,sys,math
from pathlib import Path
import torch,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from frozen import model_load,fwd,parse,sha

def main():
 p=argparse.ArgumentParser();p.add_argument('--artifacts',required=True);p.add_argument('--out',required=True);p.add_argument('--device',default='mps');a=p.parse_args();A=Path(a.artifacts);out=Path(a.out)
 st=time.monotonic();torch.manual_seed(91551);torch.set_num_threads(4)
 m,v=model_load(A,a.device);rows=json.loads((A/'train.json').read_text())
 truth={}
 for r in rows:
  if r['type']!='atomic':continue
  e,rel=parse(r['input_text'],v);dest=parse(r['target_text'],v)[-2]
  assert (e,rel) not in truth;truth[e,rel]=dest
 del rows
 es=[v[f'<e_{i}>'] for i in range(200)];rs=[v[f'<r_{i}>'] for i in range(10)]
 assert len(truth)==2000 and all(set(truth[e,r] for e in es)==set(es) for r in rs)
 ordered=[(e,r) for e in es for r in rs]
 # Generate long test before any scoring; no actual model data used.
 rng=random.Random(91552);streams=[dict(start=rng.choice(es),ops=rng.choices(rs,k=L),length=L) for L in (128,1024) for _ in range(64)]
 # All atomic roots audited; fixed padding duplicate rows keeps batch64 for last chunk.
 data=[];max_depth=8;B=64;actual_roots=0
 with torch.no_grad():
  for i in range(0,len(ordered),B):
   roots=ordered[i:i+B];pad=roots+[roots[-1]]*(B-len(roots));actual_roots+=len(pad)
   z,h=fwd(m,[list(r) for r in pad],max_depth,a.device);z=z[:len(roots)]
   truth_ids=torch.tensor([truth[r] for r in roots],device=a.device);pred=z.argmax(-1)
   correct=z.gather(-1,truth_ids[:,None,None].expand(-1,max_depth,1)).squeeze(-1)
   other=z.clone().scatter_(-1,truth_ids[:,None,None].expand(-1,max_depth,1),float('-inf')).max(-1).values
   for root,y,pr,margin in zip(roots,truth_ids.cpu().tolist(),pred.cpu().tolist(),(correct-other).cpu().tolist()):
    data.append(dict(entity=root[0],relation=root[1],target=y,pred=pr,margin=margin))
   if i%256==0:print('atomic',i,len(ordered),time.monotonic()-st,flush=True)
   out.write_text(json.dumps(dict(atomic=data,streams=streams,device=a.device,partial=len(data)<2000))+'\n')
 counts=[sum(r['pred'][d]==r['target'] for r in data) for d in range(max_depth)]
 done=[d+1 for d,n in enumerate(counts) if n==len(ordered)]
 result=dict(atomic=data,counts=counts,successful_depths=done,streams=streams,
  device=a.device,torch=torch.__version__,params=sum(p.numel() for p in m.parameters()),
  checkpoint_sha256=sha(A/'checkpoint_epoch_5019.pt'),source_train_sha256=sha(A/'train.json'),
  batch=B,actual_atomic_model_roots=actual_roots,atomic_recurrent_calls=actual_roots*max_depth,atomic_padded_token_layer_calls=actual_roots*max_depth*50*4)
 print('counts',counts,flush=True);out.write_text(json.dumps(result)+'\n')
 if done:
  depth=min(done);model_table={(r['entity'],r['relation']):r['pred'][depth-1] for r in data}
  # Alternate observed batch shapes on predeclared 64 entries, exact output parity.
  ix=list(range(len(ordered)));random.Random(91553).shuffle(ix);check=[ordered[i] for i in ix[:64]]
  mismatches=[];actual_extra=0
  with torch.no_grad():
   for off in range(0,len(check),7):
    sub=check[off:off+7];actual_extra+=len(sub);z,_=fwd(m,[list(r) for r in sub],depth,a.device)
    for root,pr in zip(sub,z[:,-1,:].argmax(-1).cpu().tolist()):
     if pr!=model_table[root]:mismatches.append(dict(root=root,expected=model_table[root],got=pr))
  result['alternate_shape_check']=dict(rows=64,batch=7,mismatches=mismatches,additional_recurrent_calls=actual_extra*depth)
  if not mismatches:
   total=0
   for s in streams:
    q=s['start'];t=s['start'];mp=[];tp=[]
    for rel in s['ops']:
     q=model_table[q,rel];mp.append(q);t=truth[t,rel];tp.append(t);total+=1
    s.update(model_path=mp,exact_path=tp,full_exact=(mp==tp))
   result.update(certified_depth=depth,all_streams_exact=sum(s['full_exact'] for s in streams),
    memoized_lookups=total,uncached_recurrent_calls=total*depth,uncached_padded_token_layer_calls=total*depth*50*4)
 else:
  result['errors']={str(d+1):[x for x in data if x['pred'][d]!=x['target']] for d in range(max_depth)}
 result['seconds']=time.monotonic()-st;out.write_text(json.dumps(result,separators=(',',':'))+'\n')
 print('done',result['seconds'],flush=True)
if __name__=='__main__':main()
