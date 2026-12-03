import gzip,json
from pyzx import Circuit,optimize
from portfolio import D,src,exact
def main():
    data=json.load(gzip.open(D/'portfolio_rows.json.gz'));gold=json.load(gzip.open(src/'8-raw.json.gz'))['gold'];out=[]
    for r in data:
        if not r['solved']:out.append(None);continue
        circuit=Circuit(8)
        for a in r['seq']:circuit.add_gate('CNOT',a//8,a%8)
        found=[r['seq']]
        for flag in (False,True):
            path=[]
            for g in optimize.basic_optimization(circuit,do_swaps=flag).gates:
                a=g.control*8+g.target
                if g.name=='CNOT':path.append(a)
                elif g.name=='SWAP':path.extend([a,8*g.target+g.control,a])
                else:raise RuntimeError(g.name)
            exact(gold[r['root']],path);found.append(path)
        out.append(min(found,key=len))
    print({k:sum(min(len(p) for p in out[50*i:50*i+k] if p is not None) for i in range(100))/100 for k in (4,8,16,50)})
    with gzip.GzipFile(D/'pyzx_pool.json.gz','wb',mtime=0) as f:f.write(json.dumps(out,separators=(',',':')).encode())
if __name__=='__main__':main()
