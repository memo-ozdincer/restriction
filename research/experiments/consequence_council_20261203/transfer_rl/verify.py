import json,gzip
from pathlib import Path
import numpy as np
import baseline as b
P=Path(__file__).resolve().parent
def terminal(seq,trajectory):
 board=np.zeros((6,7),int);player=1
 def play(c):
  assert 0<=c<7;v=np.flatnonzero(board[:,c]==0);assert len(v);i=int(v[0]);board[i,c]=player
  for di,dj in ((1,0),(0,1),(1,1),(1,-1)):
   ct=1
   for s in (1,-1):
    for k in range(1,4):
     a=i+s*k*di;z=c+s*k*dj
     if 0<=a<6 and 0<=z<7 and board[a,z]==player:ct+=1
     else:break
   if ct>=4:return True
  return False
 for ch in seq:assert not play(int(ch)-1);player=3-player
 actor=player
 p,m=b.parse(seq)
 for j,c in enumerate(trajectory):
  c-=1
  if j%2:assert c in b.opts(p,m)
  (p,m),w=b.play(p,m,c);w2=play(c);assert w==w2
  if w2:assert j==len(trajectory)-1;return int(player==actor)
  player=3-player
 assert (board!=0).all();return 0
def main():
 docs={}
 for d in sorted(P.iterdir()):
  if not d.is_dir() or not (d/'report.json').exists():continue
  r=json.loads((d/'report.json').read_text());h=json.loads((d/'history.json').read_text())
  tr=json.loads(gzip.open(d/'traces.json.gz','rb').read());total=0
  for batch in tr:
   seq=batch['root_sequences'];outs=np.asarray(batch['outcomes']).ravel();assert len(outs)==len(batch['moves'])
   for i,moves in enumerate(batch['moves']):assert terminal(seq[i//16],moves)==outs[i];total+=1
   assert sum(outs)==h[batch['t']]['wins']
  z=np.load(d/'raw.npz');st=z['starve'];assert int(st.sum())==37
  for name,x in [('heldout',z['q']),('starved',z['q'][st]),('nonstarved',z['q'][~st]),('official',z['bo']),('mirror',z['mi'])]:
   assert abs(float(x.mean())-r[name]['mean'])<1e-12 and int((x<.001).sum())==r[name]['below001']
  assert sum(x['calls'] for x in h)==r['calls'];docs[d.name]=dict(raw_games_verified=total,exact_eval_counts_reconciled=True)
 for k in ('source_sha','root_uniform_sha','steps','proposals'):assert len({json.loads((P/n/'report.json').read_text())[k] for n in docs})==1
 (P/'verified.json').write_text(json.dumps(docs,indent=2)+'\n');print(docs)
if __name__=='__main__':main()
