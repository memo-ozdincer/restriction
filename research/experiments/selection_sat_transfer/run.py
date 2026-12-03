"""Infer using the original TF graph, run ordinary native flips, and retain independent witnesses."""
import argparse,gzip,hashlib,json,os,platform,subprocess,time
from pathlib import Path
import numpy as np
import tensorflow as tf
from pysat.solvers import Solver

here=Path(__file__).parent

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def clauses(path):
    out=[]
    for ln in path.read_text().splitlines():
        ln=ln.strip()
        if ln.startswith('%'):break
        if not ln or ln.startswith(('c','p')):continue
        v=list(map(int,ln.split()))
        assert len(v)==4 and v[-1]==0 and len({abs(z) for z in v[:3]})==3
        out.append(v[:3])
    assert len(out)==1065
    return out

def native(p,bits,seed):
    env=os.environ.copy()
    if bits is not None:env['LEARNED_SAT_BITS']=bits
    else:env.pop('LEARNED_SAT_BITS',None)
    raw=subprocess.check_output(['/tmp/rrl-selection-nlsat/panel','-m32768',str(p),str(seed)],env=env,text=True)
    rows=[]
    for line in raw.splitlines():
        if line.startswith('PRE '):
            _,n,f,s=line.split();assert int(n)==len(rows)
            rows.append(dict(raw=int(f),start=s,points=[]))
        elif line.startswith('POINT '):
            _,n,step,end,best,since,witness,endpoint=line.split()
            rows[int(n)]['points'].append(dict(step=int(step),end=int(end),best=int(best),since=int(since),witness=witness,endpoint=endpoint))
    assert len(rows)==8
    return rows

def main():
    p=argparse.ArgumentParser();p.add_argument('cnfs',type=Path);p.add_argument('checkpoint',type=Path);args=p.parse_args()
    tf.compat.v1.disable_eager_execution()
    saver=tf.compat.v1.train.import_meta_graph(str(args.checkpoint)+'.meta',clear_devices=True)
    graph=tf.compat.v1.get_default_graph();ops={o.name:o for o in graph.get_operations()}
    score=graph.get_tensor_by_name('train_infer/Softmax:0')
    params=tf.compat.v1.ConfigProto(intra_op_parallelism_threads=2,inter_op_parallelism_threads=1,device_count={'GPU':0})
    entries={}
    with tf.compat.v1.Session(config=params) as sess:
        saver.restore(sess,str(args.checkpoint));sess.run(ops['dropout_rate/Assign'])
        for n in range(45,101):
            path=next(args.cnfs.rglob(f'uf250-0{n}.cnf')); cs=clauses(path)
            edges=np.array([(i,abs(l)-1+(250 if l<0 else 0)) for i,c in enumerate(cs) for l in c],dtype=np.int64)
            start=time.perf_counter()
            pred=sess.run(score,feed_dict={'train_data/input_num_vars:0':250,'train_data/input_num_clauses:0':1065,'train_data/input_edges:0':edges})
            bits=''.join(map(str,pred.argmax(1))); assert len(bits)==250
            seconds=time.perf_counter()-start
            t=time.perf_counter()
            with Solver(name='cadical195',bootstrap_with=cs) as exact:
                assert exact.solve()
                witness=''.join('1' if v>0 else '0' for v in sorted(exact.get_model(),key=abs))
                cdcl_stats=exact.accum_stats()
            cdcl_time=time.perf_counter()-t
            seed=361000+n*100
            t=time.perf_counter(); learned=native(path,bits,seed); learned_time=time.perf_counter()-t
            t=time.perf_counter(); uniform=native(path,None,seed); uniform_time=time.perf_counter()-t
            entries[n]=dict(hash=digest(path),seed=seed,bits=bits,inference_seconds=seconds,cdcl=witness,cdcl_stats=cdcl_stats,cdcl_seconds=cdcl_time,
                            learned=learned,uniform=uniform,all_learned_seconds=learned_time,all_uniform_seconds=uniform_time)
    prov=dict(base=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),dirty=subprocess.check_output(['git','status','--porcelain'],text=True).splitlines(),
              tf=tf.__version__,numpy=np.__version__,host=platform.platform(),checkpoint={x.name:digest(x) for x in args.checkpoint.parent.glob(args.checkpoint.name+'.*')})
    with gzip.open(here/'records.json.gz','wt') as f:json.dump(dict(provenance=prov,formulas=entries),f)
if __name__=='__main__':main()
