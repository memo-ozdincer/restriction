from run import *
from suite import CIRCS,apply
def depth(n,ops):
    ticks=[0]*n
    for c,t in ops: ticks[c]=ticks[t]=max(ticks[c],ticks[t])+1
    return max(ticks)
def main():
    comp=prior.Compiler();out=[]
    for root in build({16,24,32}):
        n=root['n']
        for ref in root['references']:
            if ref['file']=='canonical':ops=ref['forward']
            else:
                nums=list(map(int,(CIRCS/ref['file']).read_text().split()));ops=list(zip(nums[::2],nums[1::2]))
            expect=apply(n,ops);seq=[c*n+t for c,t in ops]
            # Forward and reverse are both valid size optimization problems for a reversible map.
            variants=[]
            for tmp,rev in [(seq,0),(seq[::-1],1)]:
                p=comp.compile(tmp,n)
                if rev:p=p[::-1]
                gates=[divmod(a,n) for a in p];assert apply(n,gates)==expect
                variants.append(dict(path=p,gates=len(p),depth=depth(n,gates)))
            out.append(dict(name=root['name'],kind=root['kind'],file=ref['file'],n=n,before=dict(gates=len(seq),depth=depth(n,ops)),after=variants))
    comp.proc.stdin.close();assert comp.proc.wait()==0
    (HERE/'references.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
if __name__=='__main__':main()
