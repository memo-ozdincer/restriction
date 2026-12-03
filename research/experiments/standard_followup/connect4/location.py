from siblings import HERE, ONNX, SOURCE, mcts, parse
from witness import Uniform, mirror
import json

class Routed:
    def __init__(self,base,b,root_uniform,child_uniform):
        uniform=Uniform(base)
        self.root=uniform if root_uniform else base
        self.other=uniform if child_uniform else base
        self.val=base.val
        self.board=b
    def policy(self,boards):
        assert len(boards)==1
        return (self.root if boards[0]==self.board else self.other).policy(boards)

def main():
    rows=[]
    base=ONNX(SOURCE/'web/models/large.onnx',[])
    for witness in json.loads((HERE/'witness.json').read_text()):
        b=parse(witness['seq'])
        if witness['reflected']:
            b=mirror(b)
        row={k:witness[k] for k in ['seq','reflected','winning']}
        for root in (False,True):
            for child in (False,True):
                move,calls,visits=mcts(Routed(base,b,root,child),b,1024)
                row[f'{int(root)}{int(child)}']=dict(move=move+1,calls=calls,visits=visits)
        assert row['00']['move']==witness['native1024']['choice']
        assert row['11']['move']==witness['uniform1024']['choice']
        rows.append(row)
    (HERE/'location.json').write_text(json.dumps(rows,indent=2)+'\n')
if __name__=='__main__':
    main()
