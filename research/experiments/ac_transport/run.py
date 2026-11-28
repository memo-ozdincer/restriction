"""Pinned native JAX checkpoint audit. Execute from ACSolverX root."""
import argparse, os, sys, time, json, hashlib, random, platform
from pathlib import Path
import numpy as np
import jax, jax.numpy as jnp
from flax.serialization import to_bytes, from_bytes
sys.path.insert(0,os.getcwd())
from envs.ac_s import ACS,EnvParams
from envs.ac_moves import setup_s_actions
from network import RelativeDualRingActorCritic
from transport import panel, unpack, pad, step, trivial, replay

L=24;H=150;R=16;SEED=20261128
jax.config.update("jax_default_matmul_precision","float32")

def restore(export_path=None):
    import orbax.checkpoint as ocp
    network=RelativeDualRingActorCritic(activation="gelu")
    dummy=network.init(jax.random.PRNGKey(SEED),jnp.zeros((1,2*L)))
    cp=Path("ppo_checkpoints/610model").resolve()
    mngr=ocp.CheckpointManager(cp,item_names=("params","solve_data","config"))
    cfg=mngr.restore(1000,args=ocp.args.Composite(config=ocp.args.JsonRestore({}))).config
    n_release=sum(1 for _ in Path("data/AC19_extended.txt").open()); t=cfg["NUM_STEPS"]
    metadata=json.loads((cp/"1000/solve_data/array_metadatas/process_0").read_text())
    n=int(metadata["array_metadatas"][0]["array_metadata"]["write_shape"][0])
    print("checkpoint solve_data size",n,"released size",n_release,"D-171",flush=True)
    sd={"solved_idx":jnp.zeros(n,dtype=jnp.bool_),"path_lengths":jnp.zeros(n,dtype=jnp.int32),"best_paths":jnp.zeros((n,t),dtype=jnp.int32)}
    restored=mngr.restore(1000,args=ocp.args.Composite(params=ocp.args.StandardRestore(dummy),solve_data=ocp.args.StandardRestore(sd)))
    if export_path: Path(export_path).write_bytes(to_bytes(restored.params))
    return network,restored.params,jax.tree.map(np.asarray,restored.solve_data),cfg

def native_step():
    actions=setup_s_actions(EnvParams(n_gen=2,max_length=L,max_steps_in_episode=H))
    def one(x,m):
        i=m%4//2;j=m%2;k1=m//(4*L)+1;k2=(m%(4*L)//4)*((-1)**j)-j
        return jax.lax.switch(i,actions,x,jnp.stack([j,k1,k2]))
    return one

def verify_native_panel(d):
    records=[r for r in d["records"] if "native_witness" in r]
    x=jnp.array([pad(tuple(tuple(w) for w in r["root"])) for r in records]); maxw=max(len(r["native_witness"]) for r in records)
    actions=np.array([r["native_witness"]+[-1]*(maxw-len(r["native_witness"])) for r in records],dtype=np.int32).T
    @jax.jit
    def f(x,acts):
        return jnp.where(acts[:,None]>=0,jax.vmap(native_step())(x,jnp.maximum(acts,0)),x)
    for a in actions:x=f(x,jnp.array(a))
    assert all(trivial(unpack(a)) for a in np.asarray(x))
    print("native stored-witness checks",len(records),flush=True)

def make_rollout(net,params,random_walk=False):
    one=native_step()
    @jax.jit
    def rollout(x,keys):
        alive=jnp.ones(len(x),dtype=jnp.bool_)
        def scan(carry,_):
            x,keys,alive=carry
            split=jax.vmap(jax.random.split)(keys)
            keys=split[:,0];sample_keys=split[:,1]
            if random_walk:
                # Uniform over packed native proposals, noops allowed and counted.
                m=jax.vmap(lambda key:jax.random.randint(key,(),0,4*L*L))(sample_keys)
            else:
                pi,value=net.apply(params,x)
                m=jax.vmap(jax.random.categorical)(sample_keys,pi.logits)
            y=jax.vmap(one)(x,m)
            y=jnp.where(alive[:,None],y,x)
            m=jnp.where(alive,m,-1)
            done=jnp.count_nonzero(y,axis=-1)==2
            alive=alive & ~done
            return (y,keys,alive),(m,y)
        return jax.lax.scan(scan,(x,keys,alive),None,length=H)[1]
    return rollout

def main():
    global H
    p=argparse.ArgumentParser();p.add_argument("--out",required=True);p.add_argument("--panel",action="store_true");p.add_argument("--smoke",action="store_true");p.add_argument("--start",type=int,default=0);p.add_argument("--end",type=int,default=-1);p.add_argument("--batch",type=int,default=4);p.add_argument("--weights",type=str,default=None);p.add_argument("--horizon",type=int,default=150)
    args=p.parse_args();H=args.horizon;out=Path(args.out).resolve();out.mkdir(parents=True,exist_ok=True)
    t0=time.monotonic()
    if args.weights:
        net=RelativeDualRingActorCritic(activation="gelu");dummy=net.init(jax.random.PRNGKey(SEED),jnp.zeros((1,2*L)));params=from_bytes(dummy,Path(args.weights).read_bytes());sd=None;cfg=json.loads(Path("ppo_checkpoints/610model/1000/config/metadata").read_text())
    else:net,params,sd,cfg=restore(out/"params.msgpack")
    print("restored",jax.devices(),int(np.count_nonzero(sd["solved_idx"])) if sd is not None else "frozen export",flush=True)
    if args.panel:
        np.savez(out/"sd_prefix.npz",**{k:v[:634] for k,v in sd.items()})
        d=panel(Path.cwd(),sd,out/"panel.json");verify_native_panel(d);print("panel",len(d["records"]),d["refusals"],flush=True);return
    if args.smoke:
        d={"records":[]}
        from ast import literal_eval
        roots=[unpack(literal_eval(s)) for s in Path("data/1190MS.txt").open()]
        for i in np.flatnonzero(sd["solved_idx"][:634])[:2]:
            d["records"].append(dict(root=roots[i],label="smoke",parent=int(i)))
    else:d=json.loads((out/"panel.json").read_text())
    roll=make_rollout(net,params)
    records=d["records"];indices=list(range(args.start,len(records) if args.end<0 else min(args.end,len(records))))
    result=[]
    for start in range(0,len(indices),args.batch):
        group=indices[start:start+args.batch];actual=len(group)
        while len(group)<args.batch:group.append(group[-1])
        xs=np.array([pad(tuple(tuple(w) for w in records[i]["root"])) for i in group],dtype=np.int32)
        x=np.repeat(xs,R,axis=0)
        keys=jnp.concatenate([jax.random.split(jax.random.fold_in(jax.random.PRNGKey(SEED),records[i]["parent"]),R) for i in group])
        acts,states=roll(jnp.asarray(x),keys)
        acts=np.asarray(acts).T.reshape(len(group),R,H)
        states=np.asarray(states).transpose(1,0,2).reshape(len(group),R,H,2*L)
        for k,i in enumerate(group[:actual]):
            root=unpack(xs[k]);rows=[]
            for a,tr in zip(acts[k],states[k]):
                q=root;path=[];snaps={};noops=0;success=False
                for ti,z in enumerate(a):
                    if z<0:break
                    q2=step(q,int(z))
                    native=unpack(tr[ti]);assert q2==native,(i,ti,q,int(z),q2,native)
                    noops+=q==q2;q=q2;path.append(int(z))
                    if ti+1 in (25,75,125):snaps[str(ti+1)]=q
                    if trivial(q):success=True;break
                m=0;peak=0
                if success:
                    target,ops,peak=replay(root,path);assert trivial(target);m=len(ops)
                rows.append(dict(success=success,path=path,noops=noops,snapshots=snaps,elementary_witness_len=m,max_success_total_len=peak))
            result.append(dict(index=i,label=records[i]["label"],parent=records[i]["parent"],rows=rows))
            print(i,records[i]["label"],sum(r["success"] for r in rows),"/",R,"elapsed",round(time.monotonic()-t0,2),flush=True)
        (out/f"rollouts_{args.start}_{args.end}.json").write_text(json.dumps(dict(config=cfg,seed=SEED,horizon=H,rollouts=R,hardware=platform.platform(),elapsed=time.monotonic()-t0,rows=result),separators=(",",":")))
    print("done",time.monotonic()-t0,flush=True)
if __name__=="__main__":main()
