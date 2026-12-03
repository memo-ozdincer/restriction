from siblings import BASE,HERE,ONNX,SOURCE,digest,legal,mcts,mv,parse,play,win
from location import Routed
import itertools
import json
import os
import subprocess
import time

def main():
    start=time.time()
    dataset=BASE/'Test_L2_R1.txt'
    parents=[r.split()[0] for r in dataset.read_text().splitlines() if 18<=len(r.split()[0])<=21]
    queries={}
    for s in parents:
        b=parse(s)
        for c in legal(b[1]):
            t,done=play(*b,c)
            if not done and not any(win(t[0]|mv(t[1],v)) for v in legal(t[1])):
                queries[s+str(c+1)]=t
    raw=subprocess.run([os.environ['PONS_SOLVER'],'-a'],input='\n'.join(queries)+'\n',text=True,capture_output=True,check=True).stdout
    scores={t[0]:list(map(int,t[1:])) for t in map(str.split,raw.splitlines())}
    assert set(scores)==set(queries)
    unique={}
    for s,b in queries.items():
        wins=[c+1 for c in legal(b[1]) if scores[s][c]>0]
        if len(wins)==1:
            unique[s]=wins[0]
    rows=[]
    net=ONNX(SOURCE/'web/models/large.onnx',[])
    for s in parents:
        children=[s+str(i) for i in range(1,8) if s+str(i) in unique]
        pair=next((ab for ab in itertools.combinations(children,2) if unique[ab[0]]!=unique[ab[1]]),None)
        if pair:
            for child in pair:
                b=queries[child]
                row=dict(seq=child,scores=scores[child],winning=unique[child])
                for k,root,inner in [('native',False,False),('root',True,False),('uniform',True,True)]:
                    c,n,v=mcts(Routed(net,b,root,inner),b,256)
                    row[k]=dict(move=c+1,calls=n,visits=v)
                rows.append(row)
    (HERE/'transfer.json').write_text(json.dumps(dict(parents=len(parents),queries=len(queries),unique=len(unique),
                    rows=rows,seconds=time.time()-start),indent=2)+'\n')
if __name__=='__main__':
    main()
