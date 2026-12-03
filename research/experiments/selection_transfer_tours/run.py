"""Replay POMO and compare native and refined selection on held-out TSP instances."""
import argparse, ctypes, gzip, hashlib, json, platform, subprocess, sys, time
from pathlib import Path

import elkai
import numpy as np
import torch

HERE = Path(__file__).resolve().parent
N = 50
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def canonical(route):
    t = np.roll(route, -int(np.argmin(route)))
    return np.ascontiguousarray(t if t[1] < t[-1] else np.r_[t[:1],t[:0:-1]],dtype=np.int32)

def length(d,t):
    return float(d[t,np.roll(t,-1)].sum())

def infer(model, xy, starts, aug):
    from TSPEnv import TSPEnv
    from TSProblemDef import augment_xy_data_by_8_fold
    env=TSPEnv(problem_size=N,pomo_size=starts)
    env.batch_size=len(xy)*aug
    inp=torch.from_numpy(xy)
    env.problems=augment_xy_data_by_8_fold(inp) if aug==8 else inp
    env.BATCH_IDX=torch.arange(env.batch_size)[:,None].expand(-1,starts)
    env.POMO_IDX=torch.arange(starts)[None,:].expand(env.batch_size,-1)
    with torch.inference_mode():
        state,_,_=env.reset()
        model.pre_forward(state)
        state,_,done=env.pre_step()
        while not done:
            selected,_=model(state)
            state,_,done=env.step(selected)
    return env.selected_node_list.numpy().reshape(aug,len(xy),starts,N).transpose(1,0,2,3).reshape(len(xy),aug*starts,N)

def nearest(d,start):
    order=[start]
    seen=np.zeros(N,dtype=bool);seen[start]=True
    for _ in range(N-1):
        node=int(np.where(seen,np.inf,d[order[-1]]).argmin()); order.append(node);seen[node]=True
    return np.array(order)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('upstream',type=Path);ap.add_argument('panel',choices=['uniform','clustered'],default='uniform',nargs='?'); args=ap.parse_args()
    sys.path.insert(0,str(args.upstream))
    from TSPModel import TSPModel
    torch.set_num_threads(2)
    model=TSPModel(embedding_dim=128,sqrt_embedding_dim=np.sqrt(128),encoder_layer_num=6,qkv_dim=16,head_num=8,logit_clipping=10,ff_hidden_dim=512,eval_type='argmax')
    ck=args.upstream/'checkpoint-1000.pt'
    model.load_state_dict(torch.load(ck,map_location='cpu',weights_only=True)['model_state_dict']);model.eval()
    rng=np.random.default_rng(931724 if args.panel=='uniform' else 931725)
    if args.panel=='uniform':
        xy=rng.random((64,N,2),dtype=np.float32)
    else:
        centers=rng.uniform(.1,.9,(64,5,2))
        xy=np.clip(np.repeat(centers,10,axis=1)+rng.normal(0,.034,(64,N,2)),0,1).astype('float32')
        for p in xy:rng.shuffle(p,axis=0)
    binary=Path('/tmp/rrl-pomo-selection/refine.so')
    subprocess.run(['c++','-O3','-std=c++17','-shared','-fPIC',str(HERE/'repair.cpp'),'-o',str(binary)],check=True)
    fn=ctypes.CDLL(str(binary)).descend
    fn.argtypes=[ctypes.c_int,np.ctypeslib.ndpointer('float64',flags='C_CONTIGUOUS'),np.ctypeslib.ndpointer('int32',flags='C_CONTIGUOUS')]
    infer(model,xy[:1],8,1)
    raw={}; timing={}
    for k,aug in [(8,1),(50,1),(50,8)]:
        start=time.perf_counter()
        raw[k*aug]=np.concatenate([infer(model,p,k,aug) for p in np.array_split(xy,8)])
        timing[str(k*aug)]=time.perf_counter()-start
    arrays={'xy':xy};rows=[]
    for k,tours in raw.items():
        arrays[f'raw{k}']=tours.astype('uint8')
    for i,points in enumerate(xy):
        d=np.ascontiguousarray(np.linalg.norm(points.astype('float64')[:,None]-points.astype('float64')[None],axis=2))
        rows_i={}
        for key,tours in [('8',raw[8][i]),('50',raw[50][i]),('400',raw[400][i]),('nearest8',np.stack([nearest(d,j) for j in range(8)]))]:
            result=[]; paths=[]
            for tour in tours:
                assert np.array_equal(np.sort(tour),np.arange(N))
                canon=canonical(tour);prior=length(d,canon)
                t=time.perf_counter();moves=fn(N,d,canon);dt=time.perf_counter()-t
                after=length(d,canon)
                assert after<=prior+1e-10
                result.append((prior,after,moves,dt));paths.append(canon.copy())
            rows_i[key]=result
            if 'fixed'+key not in arrays:arrays['fixed'+key]=[]
            arrays['fixed'+key].append(np.array(paths,dtype='uint8'))
        start=time.perf_counter()
        ints=np.rint(d*1_000_000).astype(int)
        lkh=elkai.DistanceMatrix(ints.tolist()).solve_tsp(runs=1)
        rows_i['lkh_s']=time.perf_counter()-start
        assert lkh[0]==lkh[-1] and sorted(lkh[:-1])==list(range(N))
        rows_i['lkh']=length(d,np.array(lkh[:-1]));rows_i['lkh_tour']=lkh[:-1]
        rows.append(rows_i)
    np.savez_compressed(HERE/(args.panel+'.npz'),**arrays)
    prov={p.name:sha(p) for p in args.upstream.glob('*') if p.is_file() and p.suffix in ('.py','.pt')}
    env=dict(torch=torch.__version__,numpy=np.__version__,sys=sys.version,host=platform.platform(),base=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),dirty=subprocess.check_output(['git','status','--porcelain'],text=True).splitlines(),source=prov)
    with gzip.open(HERE/(args.panel+'.json.gz'),'wt') as f:json.dump(dict(rows=rows,timing=timing,environment=env),f)

if __name__=='__main__':main()
