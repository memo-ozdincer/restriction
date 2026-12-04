import itertools,importlib.util,hashlib
from parity import *
from postprocess import Compiler
from pyzx.linalg import Mat2

def loadmod(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def neural(alpha,sel,w,compiler,n,roots,frames):
    t=time.monotonic();mats=[];tasks=[];A=list(itertools.permutations(range(8),2));AI={a:i for i,a in enumerate(A)}
    for r in roots:
        x=np.array(r['matrix'],np.uint8);c=[]
        for j,(k,p) in enumerate(frames if n!=8 else frames[:8]):
            z=alpha.orient(x,k,p);left,mid,right=sel.isolate(z) if n!=8 else ([],z,[])
            c.append((len(left)+len(right),j,left,mid,right))
        if n!=8:c=sorted(c,key=lambda a:(a[0],a[1]))[:8]
        tasks.append(c);mats.extend(z[3] for z in c)
    prepared=time.monotonic()
    seq,status,calls,unique=alpha.greedy(w['pi'],np.stack(mats),A);inference=time.monotonic()
    wins=[];num_compile=0;num_failed=0
    for i,(r,cs) in enumerate(zip(roots,tasks)):
        x=np.array(r['matrix'],np.uint8);pool=[]
        for jj,(_,j,left,mid,right) in enumerate(cs):
            k,p=frames[j];ii=i*8+jj
            if status[ii]!='solved':num_failed+=1;continue
            acts=[(n-8+A[a][0],n-8+A[a][1]) for a in seq[ii]]
            path=unframe(left+acts+right,k,p,n);verify(x,path)
            opt=compiler.compile(path,n,41817+i*50+j);verify(x,opt);num_compile+=1;pool.append(opt)
        assert pool
        wins.append(min(pool,key=len))
    return dict(seconds=time.monotonic()-t,prepare_seconds=prepared-t,inference_seconds=inference-prepared,model_calls=calls,unique_calls=unique,compile_calls=num_compile,failed=num_failed,winners=wins,mean=float(np.mean(list(map(len,wins)))))
def classical(compiler,n,roots,frames,k,top):
    t=time.monotonic();wins=[]
    for i,r in enumerate(roots):
        x=np.array(r['matrix'],np.uint8);pool=[]
        for j,(f,p) in enumerate(frames[:k]):
            z=orient(x,f,p);seq=unframe([(g.target,g.control) for g in Mat2(z.tolist()).to_cnots(optimize=False)],f,p,n);verify(x,seq)
            pool.append((len(seq),j,seq))
        pool.sort(key=lambda q:(q[0],q[1]));opts=[]
        for _,j,path in pool[:top]:
            opt=compiler.compile(path,n,41817+i*50+j);verify(x,opt);opts.append(opt)
        wins.append(min(opts,key=len))
    return dict(seconds=time.monotonic()-t,model_calls=0,synth_calls=len(roots)*k,compile_calls=len(roots)*top,failed=0,winners=wins,mean=float(np.mean(list(map(len,wins)))))
def main():
    t=time.monotonic();alpha=loadmod('alpha_live',E/'alphacnot_deep_20261203/larger/run.py')
    sel=loadmod('scale_live',E/'selection_scale/run.py');imported=time.monotonic()-t
    cp=alpha.base.R/'trained_models/Card_8/identity-mix/alphacnot_8ALL_id.pkl';t=time.monotonic()
    w,meta=alpha.base.read_checkpoint(cp,8);assert meta['sha']=='0941c3a628670052c86153906c75f21bf1f8c65656c64a76a6d1029320d6a082'
    alpha.base.forward(w['pi'],np.zeros((32,64),'f'));weights=time.monotonic()-t
    compiler=Compiler()
    out=dict(checkpoint=meta['sha'],import_sec=imported,weights_warm_sec=weights,compiler_startup_sec=compiler.startup,compiler_build_sec=compiler.build,panels=[])
    for pi,(name,n,rows,frames) in enumerate(panels()):
        meths=['neural8','pyzx8','pyzx50_top8'];runs=[]
        for rep in range(2):
            order=meths[(pi%3):]+meths[:(pi%3)]
            if rep:order=order[::-1]
            for m in order:
                if m=='neural8':r=neural(alpha,sel,w,compiler,n,rows,frames)
                elif m=='pyzx8':r=classical(compiler,n,rows,frames,8,8)
                else:r=classical(compiler,n,rows,frames,50,8)
                r.update(method=m,rep=rep);runs.append(r);print(name,m,rep,r['mean'],r['seconds'],flush=True)
        for m in meths:
            z=[r for r in runs if r['method']==m];assert z[0]['winners']==z[1]['winners']
        out['panels'].append(dict(name=name,n=n,runs=runs))
        with gzip.GzipFile(H/'live.json.gz','wb',mtime=0) as f:f.write(json.dumps(out,separators=(',',':')).encode())
    compiler.proc.stdin.close();assert compiler.proc.wait()==0
if __name__=='__main__':main()
