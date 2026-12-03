from run import *
WINLINES=[]
for c in range(7):
 for r in range(6):
  for dc,dr in ((1,0),(0,1),(1,1),(1,-1)):
   if 0<=c+3*dc<7 and 0<=r+3*dr<6:WINLINES.append(sum(1<<((c+i*dc)*7+r+i*dr) for i in range(4)))
assert len(WINLINES)==69
@functools.lru_cache(None)
def heuristic(p,m):
 o=p^m;v=0.
 for z in WINLINES:
  a=(p&z).bit_count();b=(o&z).bit_count()
  if not b:v+=(0,1,5,30,1000)[a]
  if not a:v-=(0,1,5,30,1000)[b]
 return v
@functools.lru_cache(None)
def look(p,m,d):
 if m==FULL:return 0.
 if d==0:return heuristic(p,m)
 return max(10000+d if win(p|mv(m,c)) else -look(*play(p,m,c)[0],d-1) for c in legal(m))
def search(d):
 def policy(states):
  out=np.zeros((len(states),7),'f')
  for i,(p,m) in enumerate(states):
   v=[(c,10000+d if win(p|mv(m,c)) else -look(*play(p,m,c)[0],d-1)) for c in legal(m)];best=max(q for c,q in v);cs=[c for c,q in v if q==best];out[i,cs]=1/len(cs)
  return out
 return policy

def trace(e,b,k,rng):
 path=[];actor=True
 while b[1]!=FULL:
  if actor:
   pr=e.probs(b);normal=sum(pr[c]*v for c,v in e.action_q(b,k));best=max(e.action_q(b,k-1),key=lambda x:x[1]) if k else None;force=bool(k and best[1]>normal+1e-12);c=best[0] if force else int(rng.choice(7,p=np.array(pr)/sum(pr)));row=dict(actor=True,action=c+1,forced=force,prob=pr[c],q=e.q(b,True,k),native_action_q=e.action_q(b,0),wdl=vals(*b),immediate_win=win(b[0]|mv(b[1],c)));k-=int(force)
  else:c=int(rng.choice(opts(*b)));row=dict(actor=False,action=c+1,wdl=vals(*b))
  b,w=play(*b,c);path.append(row)
  if w:return path,actor
  actor=not actor
 return path,False

def main():
 d=json.load(open(P/'results.json'));z=np.load(P/'checkpoint-1024.npz');m=Policy(42);m.w=[z[f'w{i}'] for i in range(4)];e=Exact(m.probs);t=Exact(tactical);l2=Exact(search(2));l4=Exact(search(4));rows=[]
 for r in d['benchmark']:
  s=r['sequence'];p=r['policies'];criterion=p['1024']['native']>.8 and p['tactical']['native']<.4;special=s=='4671167123231352464737331514674476'
  if not criterion and not special:continue
  b=parse(s);q=dict(sequence=s,score=r['score'],native=p['1024']['native'],tactical=p['tactical']['native'],mirror=e.q(mirror(b),True,0),d2=l2.q(b,True,0),d4=l4.q(b,True,0),action=p['1024']['action'],probs=p['1024']['prob'],official=r['official']);rows.append(q);print(s,q['native'],q['mirror'],q['tactical'],q['d2'],q['d4'],flush=True)
  if special:
   rng=np.random.default_rng(8043);pa,w=trace(e,b,2,rng);assert w; q['two_trace']=pa;q['q0']=e.q(b,True,0);q['q1']=e.q(b,True,1);q['q2']=e.q(b,True,2);q['d2_two']=l2.q(b,True,2);q['d4_two']=l4.q(b,True,2)
 (P/'raw_audit.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
