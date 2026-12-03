from run import *
def main():
    data=json.load(gzip.open(HERE/'routes.json.gz'))
    comp=Compiler()
    out=[]
    for panel in data['result']:
        ns=panel['n']; rows=[]
        for root in panel['roots']:
            x=np.array(root['matrix'],np.uint8);seqs=[]
            for kind,perm in panel['frames']:
                ori=alpha.orient(x,kind,perm)
                left,mid,right=isolate(ori)
                circ=synth_cnot_count_full_pmh(mid.astype(bool))
                gates=[tuple(ns-8+circ.find_bit(q).index for q in op.qubits) for op in circ.data]
                seq=[ns*c+t for c,t in back(left+gates[::-1]+right,kind,perm)]
                check(x,seq,ns)
                seqs.append(dict(seq=seq))
            ix,secs=resolve(seqs,x,ns,comp)
            rows.append(dict(rows=seqs,indexes=ix,postprocess_seconds=secs))
        out.append(rows)
    comp.proc.stdin.close();assert comp.proc.wait()==0
    with gzip.GzipFile(HERE/'matched.json.gz','wb',mtime=0) as f:
        f.write(json.dumps(out,separators=(',',':')).encode())
if __name__=='__main__': main()
