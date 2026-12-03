from run import *
def full_rank(x,path,n):
    # Build the complete linear map from the identity in the opposite direction.
    rows=np.eye(n,dtype=np.uint8)
    for a in reversed(path):
        c,t=divmod(a,n)
        rows[t]=np.bitwise_xor(rows[c],rows[t])
    assert np.array_equal(rows,x)
def main():
    dense='--dense' in sys.argv
    data=json.load(gzip.open(HERE/('dense.json.gz' if dense else 'screen.json.gz')))
    frames={w['n']:w['frames'] for w in json.load(gzip.open(HERE/'routes.json.gz'))['result']}
    c=Compiler();res=[]
    for panel in data:
        n=panel['n'];q=n-8;records={};rr=panel['roots'];before=time.perf_counter()
        earlier=panel['arms']['raw50'];outs=[]
        for root,bank in zip(rr,earlier['rows']):
            x=np.array(root['matrix'],np.uint8)
            valid=sorted((r for r in bank['rows'] if 'raw' in r),key=lambda r:(len(r['raw']),r['index']))
            ties=[r for r in valid if len(r['raw'])==len(valid[0]['raw'])]
            by_j={}
            for r in valid[:8]+ties:
                j=r['index']
                if j not in by_j:
                    opt=c.compile(r['raw'],n);full_rank(x,opt,n);by_j[j]=opt
            outs.append(dict(processed=by_j,top8=min(len(by_j[r['index']]) for r in valid[:8]),
                             tie=min(len(by_j[r['index']]) for r in ties),ties=len(ties),united=len(by_j)))
        records['strong50']=dict(rows=outs,extra_seconds=time.perf_counter()-before)
        for k in (8,16):
            start=time.perf_counter();outs=[]
            for root in rr:
                x=np.array(root['matrix'],np.uint8);choices=[];candidates=[]
                for j,(kind,p) in enumerate(frames[n]):
                    left,mid,right=isolate(alpha.orient(x,kind,p))
                    choices.append((len(left)+len(right),j,left,mid,right))
                for cost,j,left,mid,right in sorted(choices,key=lambda val:(val[0],val[1]))[:k]:
                    kind,p=frames[n][j]
                    circ=synth_cnot_count_full_pmh(mid.astype(bool))
                    raw=[(q+circ.find_bit(ins.qubits[0]).index,q+circ.find_bit(ins.qubits[1]).index) for ins in circ.data]
                    seq=[n*a+b for a,b in back(left+raw[::-1]+right,kind,p)]
                    full_rank(x,seq,n);opt=c.compile(seq,n);full_rank(x,opt,n)
                    candidates.append(dict(j=j,seq=opt))
                outs.append(dict(win=min(len(r['seq']) for r in candidates),rows=candidates))
            records[f'pmh{k}']=dict(rows=outs,seconds=time.perf_counter()-start)
        for arm in panel['arms'].values():
            for root,record in zip(rr,arm['rows']):
                for row in record['rows']:
                    if 'compiled' in row:
                        full_rank(np.array(root['matrix']),row['compiled'],n)
        res.append(records)
        print(n,{k:(sum(z['win'] if k.startswith('pmh') else z['top8'] for z in a['rows']),a.get('seconds')) for k,a in records.items()},flush=True)
    c.proc.stdin.close();assert c.proc.wait()==0
    with gzip.GzipFile(HERE/('dense_controls.json.gz' if dense else 'controls.json.gz'),'wb',mtime=0) as f:f.write(json.dumps(res,separators=(',',':')).encode())
if __name__=='__main__':main()
