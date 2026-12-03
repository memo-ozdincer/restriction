from siblings import BASE, HERE, ONNX, SOURCE, legal, mcts, parse, search
from mcts_check import mirror
import json
import numpy as np

class Uniform:
    def __init__(self, net):
        self.net=net
        self.val=net.val
    def policy(self, boards):
        self.net.policy(boards)
        output=np.zeros((len(boards),7))
        for i,(_,m) in enumerate(boards):
            columns=legal(m)
            output[i,list(columns)]=1/len(columns)
        return output

def main():
    source=json.loads((HERE/'siblings.json').read_text())
    pairs=[pair for pair in source['pairs'] if any(x.get('puct1024',x['winning'])!=x['winning'] for x in pair)]
    net=ONNX(SOURCE/'web/models/large.onnx',[])
    rows=[]
    for pair in pairs:
        for item in pair:
            for reflected in (False,True):
                seq=item['seq']
                b=parse(seq)
                w=item['winning']
                if reflected:
                    b=mirror(b)
                    w=8-w
                row=dict(seq=seq,reflected=reflected,winning=w)
                for d in (4,6,8):
                    probs=search(d)([b])[0]
                    row[f'depth{d}']=[c+1 for c in range(7) if probs[c]]
                for label,network,n in [('native1024',net,1024),('uniform1024',Uniform(net),1024),('native4096',net,4096)]:
                    choice,calls,visits=mcts(network,b,n)
                    row[label]=dict(choice=choice+1,calls=calls,visits=visits)
                rows.append(row)
                print(seq,reflected,w,row['depth8'],row['uniform1024']['choice'],row['native4096']['choice'],flush=True)
    (HERE/'witness.json').write_text(json.dumps(rows,indent=2)+'\n')

if __name__=='__main__':
    main()
