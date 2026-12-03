from raw_audit import *
import onnxruntime as ort
SOURCE=Path(os.environ.get('C4_AZ_SOURCE','/tmp/c4-az.xI04Rj'))

def collect(b,actor,seen,states):
 if b[1]==FULL or (b,actor) in seen:return
 seen.add((b,actor));v=value(*b)
 if actor and v!=1 or not actor and v!=-1:return
 if actor:states.add(b);cs=opts(*b)
 else:cs=opts(*b)
 for c in cs:
  r,w=play(*b,c)
  if not w:collect(r,not actor,seen,states)
def encode(states):
 a=np.zeros((len(states),3,6,7),'f')
 for i,(p,m) in enumerate(states):
  for c in range(7):
   for r in range(6):
    bit=1<<(7*c+r);a[i,0,r,c]=bool(p&bit);a[i,1,r,c]=bool((p^m)&bit)
  a[i,2]=float(m.bit_count()%2==0)
 return a
class ONNX:
 def __init__(self,path,states):
  opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1;self.s=ort.InferenceSession(str(path),sess_options=opts,providers=['CPUExecutionProvider']);self.memo={};self.val={};self.precompute(states)
 def precompute(self,states):
  for start in range(0,len(states),256):
   b=states[start:start+256];inp=encode(b);shape=self.s.get_inputs()[0].shape
   if isinstance(shape[0],int) and shape[0]==1:out=[self.s.run(None,{'board_state':x[None]}) for x in inp];logit=np.concatenate([x[0] for x in out]);vs=np.concatenate([x[1] for x in out]).ravel()
   else:logit,vs=self.s.run(None,{'board_state':inp});vs=vs.ravel()
   logit[~masks(b)]=-1e9;pr=np.exp(logit-logit.max(1,keepdims=True));pr/=pr.sum(1,keepdims=True)
   self.memo.update(zip(b,pr));self.val.update(zip(b,vs.tolist()))
 def policy(self,states):
  missing=[b for b in states if b not in self.memo]
  if missing:self.precompute(missing)
  return np.array([self.memo[b] for b in states])
 def greedy(self,states):
  p=self.policy(states);a=np.zeros_like(p);a[np.arange(len(states)),p.argmax(1)]=1;return a

def main():
 start=time.time();d=json.load(open(P/'results.json'));bs=[(r,parse(r['sequence'])) for r in d['benchmark']];states=set();seen=set()
 for r,b in bs:collect(b,True,seen,states);collect(mirror(b),True,seen,states)
 print('actor states',len(states),flush=True);arr=sorted(states);out={};t=Exact(tactical);cl=Exact(search(4));mfiles={}
 for name in ('tiny','medium','large'):
  path=SOURCE/'web/models'/f'{name}.onnx';mfiles[name]=digest_file(path);net=ONNX(path,arr);e=Exact(net.policy);greedy=Exact(net.greedy);rows=[]
  for r,b in bs:
   base=e.q(b,True,0);pr=e.probs(b);q=dict(sequence=r['sequence'],native=base,greedy=greedy.q(b,True,0),mirror=e.q(mirror(b),True,0),root_probs=pr,root_value=net.val[b],optimal_mass=sum(pr[c] for c in opts(*b)),tactical=r['policies']['tactical']['native'],depth4=cl.q(b,True,0))
   if base<.05:
    q.update(one=e.q(b,True,1),two=e.q(b,True,2),tactical_one=t.q(b,True,1),tactical_two=t.q(b,True,2),depth4_one=cl.q(b,True,1),depth4_two=cl.q(b,True,2));
    if q['two']>.9:
     tr,w=trace(e,b,2,np.random.default_rng(9283));q['trace']=tr;q['trace_won']=bool(w)
   rows.append(q)
  out[name]=rows;print(name,'native',np.mean([x['native'] for x in rows]),'greedy',np.mean([x['greedy'] for x in rows]),'bad',sum('two'in x for x in rows),'2-rescue',sum(x.get('two',0)>.9 for x in rows),flush=True)
 (P/'pretrained_results.json').write_text(json.dumps(dict(wall_seconds=time.time()-start,source_revision='a936aadd74a6a6dd9035e576b89aeb5a3ea7ef73',source_model_sha256=mfiles,onnxruntime=ort.__version__,actor_states=len(states),rows=out),indent=2))
if __name__=='__main__':main()
