"""Run real budget-limited neighborhood scans, then verify routes against an uncapped bank."""
import argparse,ctypes,gzip,hashlib,importlib.util,json,platform,subprocess,sys,time
from pathlib import Path
import numpy as np
import torch

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'selection_transfer_tours'
spec=importlib.util.spec_from_file_location('old_tours',SOURCE/'run.py')
old=importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
BUDGETS=[8,16,32]
RULES=['chronological','raw_complete','round_robin','race_cost','race_gain','dynamic_gain']

class Arena:
    def __init__(self,d,paths,fn,cache=True):
        self.d=d;self.fn=fn;self.cache=cache
        self.table={};self.paths=[tuple(map(int,old.canonical(t))) for t in paths]
        self.lengths=[old.length(d,np.array(t)) for t in self.paths];self.last=[0.]*len(paths)
        self.active=set(range(len(paths))); self.best=min(self.lengths);self.winner=self.paths[self.lengths.index(self.best)]
        self.issued=0;self.log=[]
    def visit(self,index,budget):
        old_path=self.paths[index]
        key=old_path if self.cache else (index,old_path)
        hit=key in self.table
        if not hit:
            if self.issued>=budget:return False
            tour=np.array(old_path,dtype='int32')
            moved=self.fn(len(tour),self.d,tour)
            target=tuple(map(int,old.canonical(tour))) if moved else None
            self.table[key]=target
            self.issued+=1
        dest=self.table[key]
        if dest is None:
            self.active.remove(index)
            self.last[index]=0.
        else:
            updated=old.length(self.d,np.array(dest))
            self.last[index]=self.lengths[index]-updated
            assert self.last[index]>0
            self.lengths[index]=updated;self.paths[index]=dest
            if updated<self.best:
                self.best=updated;self.winner=dest
        self.log.append([index,int(hit),int(dest is not None),self.lengths[index]])
        return True
    def finish(self,index,budget):
        while index in self.active:
            if not self.visit(index,budget):return False
        return True
    def run(self,budget,rule):
        t0=time.perf_counter()
        if rule.startswith('race') or rule=='dynamic_gain':
            for j in range(len(self.paths)):
                if not self.visit(j,budget):break
        time_slice=0
        while self.active:
            if rule=='chronological':
                candidate=min(self.active)
            elif rule=='round_robin':
                candidate=min(self.active,key=lambda j:(j-time_slice)%len(self.paths))
                time_slice=(candidate+1)%len(self.paths)
            else:
                candidate=min(self.active,key=lambda j:(self.lengths[j]-(self.last[j] if rule in ['race_gain','dynamic_gain'] else 0),j))
            part=self.visit if rule in ['round_robin','dynamic_gain'] else self.finish
            if not part(candidate,budget):break
        return dict(cost=self.best,route=self.winner,scans=self.issued,steps=self.log,seconds=time.perf_counter()-t0)

def run_root(points,paths,fn):
    xy=points.astype('float64')
    d=np.ascontiguousarray(np.linalg.norm(xy[:,None]-xy,axis=2))
    all_arms={}
    for budget in BUDGETS:
        all_arms[budget]={}
        for rule in RULES:
            arena=Arena(d,paths,fn)
            result=arena.run(budget,rule);assert result['scans']<=budget
            all_arms[budget][rule]=result
    arena=Arena(d,paths,fn)
    oracle=arena.run(10000,'chronological')
    assert not arena.active
    return dict(arms=all_arms,full=oracle)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('upstream',type=Path)
    args=ap.parse_args();sys.path.insert(0,str(args.upstream))
    from TSPModel import TSPModel
    torch.set_num_threads(2)
    model=TSPModel(embedding_dim=128,sqrt_embedding_dim=np.sqrt(128),encoder_layer_num=6,qkv_dim=16,head_num=8,logit_clipping=10,ff_hidden_dim=512,eval_type='argmax')
    ck=args.upstream/'checkpoint-1000.pt'
    model.load_state_dict(torch.load(ck,map_location='cpu',weights_only=True)['model_state_dict']);model.eval()
    binary=Path('/tmp/rrl-pomo-selection/one_scan.so')
    subprocess.run(['c++','-O3','-std=c++17','-shared','-fPIC',str(HERE/'race.cpp'),'-o',str(binary)],check=True)
    fn=ctypes.CDLL(str(binary)).steepest_scan
    fn.argtypes=[ctypes.c_int,np.ctypeslib.ndpointer('float64',flags='C_CONTIGUOUS'),np.ctypeslib.ndpointer('int32',flags='C_CONTIGUOUS')]
    provenance=dict(base=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),dirty=subprocess.check_output(['git','status','--porcelain'],text=True).splitlines(),platform=platform.platform(),sha=old.sha(ck),torch=torch.__version__,numpy=np.__version__)
    for panel,seed in [('uniform',329147),('clustered',329148),('diagnostic',None)]:
        start=time.perf_counter()
        if seed is not None:
            rng=np.random.default_rng(seed)
            if panel=='uniform':xy=rng.random((128,50,2),dtype=np.float32)
            else:
                centers=rng.uniform(.1,.9,(128,5,2));xy=np.clip(np.repeat(centers,10,axis=1)+rng.normal(0,.034,(128,50,2)),0,1).astype('float32')
                for p in xy:rng.shuffle(p,axis=0)
            raw=np.concatenate([old.infer(model,p,8,1) for p in np.array_split(xy,16)])
        else:
            bank=np.load(SOURCE/'clustered.npz');xy=bank['xy'][28:29];raw=bank['raw8'][28:29]
        generation=time.perf_counter()-start
        assert np.all(np.sort(raw,axis=2)==np.arange(50))
        np.savez_compressed(HERE/(panel+'.npz'),xy=xy,raw=raw.astype('uint8'))
        rows=[run_root(p,t,fn) for p,t in zip(xy,raw)]
        with gzip.open(HERE/(panel+'.json.gz'),'wt') as f:json.dump(dict(rows=rows,provenance=provenance,generation_seconds=generation,seed=seed),f)
if __name__=='__main__':main()
