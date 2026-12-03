from siblings import HERE, ONNX, SOURCE, mcts, parse
from witness import Uniform
import json
import time

def main():
    start=time.time()
    pairs=json.loads((HERE/'siblings.json').read_text())['pairs']
    net=ONNX(SOURCE/'web/models/large.onnx',[])
    uniform=Uniform(net)
    rows=[]
    for i,pair in enumerate(pairs):
        for item in pair:
            b=parse(item['seq'])
            row=dict(pair=i,seq=item['seq'],winning=item['winning'])
            for k,model in [('native',net),('uniform',uniform)]:
                c,n,v=mcts(model,b,256)
                row[k]=dict(move=c+1,calls=n,visits=v)
            rows.append(row)
    (HERE/'population.json').write_text(json.dumps(dict(rows=rows,seconds=time.time()-start),indent=2)+'\n')
if __name__=='__main__':
    main()
