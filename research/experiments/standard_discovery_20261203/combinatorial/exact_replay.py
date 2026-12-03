from gset_control import *
def main():
 A,e=read(55);n=A.shape[0];M=setup(A);x=np.random.default_rng(410342).standard_normal((4,n),dtype='f');degree=np.asarray(A.sum(1)).ravel();obs=np.stack([x,np.broadcast_to(degree/3,(4,n))],-1);p=SRC/'results'/'cut-42-fixed.json';w={k:np.array(v,'f') for k,v in json.load(open(p))['weights'].items()};h=np.zeros((4,n,16),'f');bx=obs@w['obs']+w['bias'];trace=[];norms=[];state=None
 for t in range(377):
  near=(M@h.transpose(1,0,2).reshape(n,-1)).reshape(n,4,16).transpose(1,0,2);h=np.tanh(h@w['self']+near@w['near']+bx);logit=h@w['out']+w['ob'][0];sign=np.where(logit[3]>0,1,-1)
  if t==292:state=h[3].copy();margin=logit[3].copy();s=sign
  if t>=292:trace.append(sign.tolist());norms.append(float(np.linalg.norm(h[3])))
 scores=[score(np.array(z),e) for z in trace];case=next(z for z in json.load(gzip.open(P/'gset_escape.json.gz','rt')) if z['pairgain']<=0 and z['next_higher_tick'] is not None);assert scores==case['path'] and trace[0]==case['before'] and trace[-1]==case['after'];assert score(s,e)==10021
 top=json.load(gzip.open(P/'gset_control.json.gz','rt'))['selected'];out=[]
 for _,a,b,c in top:
  q=np.zeros_like(x[3])
  for _ in range(293):q=np.tanh(c*q-a*(M@q)+b*x[3])
  init={'sign':s.astype('f'),'learned_margin':np.tanh(margin),'retained_abs':s*np.maximum(np.abs(q),1e-6)}
  for kind,h0 in init.items():
   u=h0.copy();assert np.array_equal(np.where(u>0,1,-1),s);vs=[]
   for t in range(512):
    u=np.tanh(c*u-a*(M@u)+b*x[3]);v=score(np.where(u>0,1,-1),e);vs.append(v)
   out.append(dict(params=[a,b,c],init=kind,values=vs,max84=max(vs[:84]),max512=max(vs),first_better=next((j+1 for j,v in enumerate(vs) if v>10021),None)))
 print('scalar matched cut results',[(z['params'],z['init'],z['max84'],z['max512'],z['first_better']) for z in out])
 with gzip.GzipFile(P/'exact_replay.json.gz','wb',mtime=0) as f:f.write(json.dumps(dict(scores=scores,raw_cuts=trace,norms=norms,original_hidden=state.tolist(),original_margin=margin.tolist(),scalar=out),separators=(',',':')).encode())
if __name__=='__main__':main()
