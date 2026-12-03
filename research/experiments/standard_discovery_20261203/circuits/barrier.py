import json,time
from collections import deque
from pathlib import Path
from plateau import edits,nxt,matrix
P=Path(__file__).resolve().parent

def search(w,peak,cap=100000):
    prev={w:None};q=deque([w]);t0=time.time();out=None;cens=False;expanded=0
    while q:
      u=q.popleft();expanded+=1
      for e in edits(u,'all'):
        v=nxt(u,e)
        if len(v)>peak or v in prev:continue
        if len(prev)>=cap:cens=True;break
        prev[v]=(u,e)
        if len(v)<len(w):out=v;break
        q.append(v)
      if cens or out is not None:break
    seq=None
    if out is not None:
      seq=[];v=out
      while prev[v] is not None:
        v,e=prev[v];seq.append(e)
      seq=seq[::-1];v=w
      for e in seq:v=nxt(v,e);assert matrix(v)==matrix(w)
      assert v==out
    return dict(peak=peak,visited=len(prev),expanded=expanded,censored=cens,found=seq is not None,witness=seq,terminal=out,seconds=time.time()-t0)

def main():
    rows=[]
    for row in json.loads((P/'plateau.json').read_text())['rows']:
      if row['length']<=row['opt'] or row.get('witness'):continue
      w=tuple(row['word']);results=[]
      for k in range(3):
        r=search(w,len(w)+k);results.append(r);print(row['arm'],row['root_id'],r,flush=True)
        if r['found'] or r['censored']:break
      rows.append(dict(root=row,searches=results))
    (P/'barrier.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
