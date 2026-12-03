from pathlib import Path
import json,gzip,hashlib,time
import numpy as np
import run as r
a=r.a;aa=r.aa;HERE=r.HERE;SOURCE=r.SOURCE
def block(w,i):
    return {k.replace(f'blocks.{i}.','block.',1):v for k,v in w.items() if k.startswith(f'blocks.{i}.')}
def run(w,blocks,x,h,schedule):
    q=a.linear(w,x[:,:1],'enc');rows=a.linear(w,x[:,1:],'enc');ps=[];qs=[q]
    for i in schedule:
        q=r.step(blocks[i],q,rows);qs.append(q);ps.append(r.decode(w,q))
    return qs,rows,np.stack(ps,1)
def cross(w,blocks,src,recipient,cut,h):
    q=src[0][cut];rows=src[1];ps=[src[2][:,t] for t in range(cut)]
    for _ in range(cut,h):
        q=r.step(blocks[recipient],q,rows);ps.append(r.decode(w,q))
    return np.stack(ps,1)
def main():
    ts=time.time();out=[];raw=[];files=sorted((SOURCE/'source_weights/results').glob('*-soft01.json'))
    for bank,n,h,kind,cuts in r.BANKS:
        x,y=aa.bank(n,h,kind,r.N,4)
        for file in files:
            w=a.load_pt(file.with_suffix('.pt')); ref=json.loads((SOURCE/'results/frozen'/file.name).read_text());assert a.digest(w)==ref['weights_hash']
            bs=[block(w,i) for i in range(4)];cache={}
            for i,mode in [(0,'single0'),(3,'single3'),(-1,'rotate0')]:
                sch=[j%4 for j in range(h)] if i==-1 else [i]*h
                d=[run(w,bs,xx,h,sch) for xx in np.array_split(x,4)]
                qs=[np.concatenate([v[0][j] for v in d]) for j in range(h+1)]
                rows=np.concatenate([v[1] for v in d]);ps=np.concatenate([v[2] for v in d])
                assert np.array_equal(ps,np.concatenate([aa.forward(w,xx,h,mode) for xx in np.array_split(x,4)]).argmax(-1))
                cache[i]=(qs,rows,ps)
            p0,p3,nat=[cache[i][2] for i in [0,3,-1]]
            for cut in cuts:
                d=dict(bank=bank,file=file.stem,cut=cut,p0=r.count(p0[:,-1]==y[:,-1]),p3=r.count(p3[:,-1]==y[:,-1]),native=r.count(nat[:,-1]==y[:,-1]),both_fail=r.count((p0[:,-1]!=y[:,-1])&(p3[:,-1]!=y[:,-1])),both_win=r.count((p0[:,-1]==y[:,-1])&(p3[:,-1]==y[:,-1])),cross={})
                t=dict(bank=bank,file=file.stem,cut=cut,p0=p0.tolist(),p3=p3.tolist(),native=nat.tolist(),cross={})
                for src,dst in [(0,3),(3,0)]:
                    s=cache[src];assert np.array_equal(cross(w,bs,s,src,cut,h),s[2])
                    z=[]
                    for ix in np.array_split(np.arange(len(x)),4):z.append(cross(w,bs,([v[ix] for v in s[0]],s[1][ix],s[2][ix]),dst,cut,h))
                    z=np.concatenate(z);label=f'{src}{dst}';stats=r.sums(p0,p3,z,z[:,cut-1],y,cut)
                    rescue=(p0[:,-1]!=y[:,-1])&(p3[:,-1]!=y[:,-1])&(z[:,-1]==y[:,-1]);stats['rescue_native_failed']=r.count(rescue&(nat[:,-1]!=y[:,-1]));stats['rescue_native_failed_all_path']=r.count(rescue&(nat[:,-1]!=y[:,-1])&(z==y).all(1))
                    d['cross'][label]=stats;t['cross'][label]=z.tolist()
                out.append(d);raw.append(t)
            print(bank,file.stem,flush=True)
    manifest=dict(seconds=time.time()-ts,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),plan_sha256=hashlib.sha256((HERE/'BLOCK_PLAN.md').read_bytes()).hexdigest(),files={f.stem:hashlib.sha256(f.with_suffix('.pt').read_bytes()).hexdigest() for f in files})
    (HERE/'block_results.json').write_text(json.dumps(dict(manifest=manifest,panels=out),indent=2)+'\n')
    with gzip.GzipFile(HERE/'block_traces.json.gz','wb',mtime=0) as g:g.write(json.dumps(raw,separators=(',',':')).encode())
if __name__=='__main__':main()
