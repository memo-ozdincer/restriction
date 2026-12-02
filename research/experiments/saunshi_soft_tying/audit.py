"""Independent final-weight CPU NumPy replay and phase-interchange counterfactual."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import base_audit as a
ROOT=Path(__file__).resolve().parent

def forward(w,x,hops,arch='static',schedule=None):
    q=a.linear(w,x[:,0:1],'enc');rows=a.linear(w,x[:,1:],'enc');out=[]
    if 'block.q.weight' in w:return _original(w,x,hops,arch)
    blocks=[{k.replace(f'blocks.{i}.','block.',1):v for k,v in w.items() if k.startswith(f'blocks.{i}.')} for i in range(4)]
    for t in range(hops):
        b=t%4 if schedule is None else schedule[t%len(schedule)]
        q=a.block(blocks[b],q,np.concatenate([q,rows],1));out.append(a.linear(w,a.norm(w,q[:,0],'final'),'out'))
    return np.stack(out,1)
_original=a.forward
# Reuse independent verifier and evaluation bank routines, but call our NumPy periodic dynamics.
a.forward=forward
LABELS=[f'8-{h}-random' for h in (1,2,3,4)]+['16-7-long','16-11-long','16-15-long','16-31-long','counterfactual']

def replay(path):
    r=json.loads(path.read_text());w=a.load_pt(path.with_suffix('.pt'));assert a.digest(w)==r['final']
    out=[];maxdiff=0
    for k in LABELS:
        ref=r['eval'][k]
        if k=='counterfactual':z=a.eval_cf(w,'static')
        else:
            n,h,kind=k.split('-',2);z=a.eval_bank(w,int(n),int(h),kind,ref['N'],'static')
        delta={}
        for field,val in z.items():
            if field=='expected':
                diff=abs(val-ref[field]);maxdiff=max(diff,maxdiff)
                if diff>1e-4:delta[field]=[val,ref[field]]
            elif val!=ref[field]:delta[field]=[val,ref[field]]
        if delta:out.append(dict(bank=k,mismatch=delta))
    # Frozen phase-reordering diagnostic, registered in FOLLOWUP_PLAN.md.
    x,f,s,rng=a.gen(98100+1600+15+30000,16,256,True);y=a.oracle(x,15)
    phase={}
    choices={f'rotate{i}':[(i+j)%4 for j in range(4)] for i in range(4)}|{f'single{i}':[i] for i in range(4)}
    for name,sched in choices.items():
        z=np.concatenate([forward(w,xx,15,schedule=sched) for xx in np.array_split(x,8)]);ok=z.argmax(-1)==y
        phase[name]=dict(final=int(ok[:,-1].sum()),all_steps=int(ok.all(1).sum()),traj_correct=ok.sum(0).tolist())
    return dict(file=path.name,panels=len(LABELS),max_expected_difference=maxdiff,mismatches=out,phase=phase)

def main():
    files=sorted((ROOT/'results').glob('*.json'));records=[json.loads(p.read_text()) for p in files];assert len(records)==24
    assert {r['seed'] for r in records}=={42,43,44}
    manifest={p:sha for sha,p in (l.split() for l in (ROOT/'inputs.sha256').read_text().splitlines())}
    for seed in (42,43,44):
        rr=[r for r in records if r['seed']==seed];assert len(rr)==8
        f=json.loads((ROOT/'inputs'/f'prefix-static-{seed}-ce.json').read_text());assert f['qualified']
        assert {r['source_fork'] for r in rr}=={f['fork']}
        assert {r['source_file_sha256'] for r in rr}=={manifest[f'inputs/prefix-static-{seed}-ce.pt']}
        for k in ('updates','attempts','data_digest','noise_digest','action_digest','node_ticks','attention_pair_ticks'):
            assert len({r['counts'][k] for r in rr})==1,(seed,k)
        for r in rr:
            c=r['counts'];assert c['updates']==r['steps']==600 and c['attempts']==600*24*8
            assert c['attention_pair_ticks']==c['node_ticks']*9
            assert c['reg_pairs']==(600*18 if r['mode'].startswith('soft') else 0)
            assert abs(r['init_similarity']['adjacent_mean']-1)<1e-6
            assert all(r['eval'][k]['bank_sha256']==f['eval'][k]['bank_sha256'] for k in r['eval'])
        assert len({r['initial_model_opt_hash'] for r in rr if r['mode']!='hard'})==1
        assert {r['initial_model_opt_hash'] for r in rr if r['mode']=='hard'}=={f['fork']}
    # No Torch dependency for final-state and verifier replay.
    out=[replay(p) for p in files]
    print(json.dumps(dict(endpoints=len(out),replayed_panels=sum(x['panels'] for x in out),max_expected_difference=max(x['max_expected_difference'] for x in out),endpoints_with_mismatches=sum(bool(x['mismatches']) for x in out),records=out),indent=2))
if __name__=='__main__':main()
