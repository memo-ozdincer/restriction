"""Post-hoc audit of archived balanced-history weights; no training."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import numpy as np
from run import (ALL, TRAIN, TEST, N, T, EVENT, MODES, forward, event,
                 encode_input, evaluate, sample_tasks, rollout, lookup_reference,
                 binding_probe)

HERE=Path(__file__).resolve().parent
FOLLOWUP=HERE.parent/'internal_computation_followup'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stratified_binding(w,view,seed=567,per_pair=256):
    """Hold everything except observed outcome fixed, compare favorite vs others.

    The favorite is the no-history argmax in the current public inventory and
    target. Matching outcomes establish that the tested identity is correct;
    every one of the three alternative outcomes establishes it is incorrect.
    All 16 label/target pairs are equally represented, independent of prior.
    """
    rng=np.random.default_rng(seed)
    n=per_pair*N*N
    target=np.repeat(np.arange(N),N*per_pair)
    label=np.tile(np.repeat(np.arange(N),per_pair),N)
    previous_target=rng.integers(N,size=n)
    previous_order=ALL[rng.integers(len(ALL),size=n)]
    current_order=ALL[rng.integers(len(ALL),size=n)]
    old_idx=label if view=='identity' else np.argmax(previous_order==label[:,None],axis=1)
    cur_idx=label if view=='identity' else np.argmax(current_order==label[:,None],axis=1)
    h=np.zeros((n,T,EVENT),np.float32)
    _,q=forward(encode_input(target,current_order,h),w)
    prior=q[np.arange(n),cur_idx]
    favorite=q.argmax(1)==cur_idx
    p=[]
    for offset in range(N):
        h[:,0]=event(previous_target,previous_order,old_idx,(target+offset)%N)
        _,q=forward(encode_input(target,current_order,h),w)
        p.append(q[np.arange(n),cur_idx])
    matching=p[0]; mismatch=np.mean(p[1:],axis=0)
    result={}
    for key,mask in [('favorite',favorite),('nonfavorite',~favorite)]:
        result[key]=dict(cases=int(mask.sum()),prior=float(prior[mask].mean()),
                         matching=float(matching[mask].mean()),
                         mismatching=float(mismatch[mask].mean()),
                         selective_delta=float((matching[mask]-mismatch[mask]).mean()))
    return result


def audit(root):
    summary_path=root/'summary.json'
    records=json.loads(summary_path.read_text())
    assert len(records)==16
    assert len({(x['view'],x['sampler'],x['seed']) for x in records})==16
    for seed in (42,43,44,45):
        q=[x for x in records if x['seed']==seed]
        assert len(q)==4 and len({x['initial_hash'] for x in q})==1
        assert len({x['totals']['primitive_transition_slots'] for x in q})==1
    for chem in (TRAIN,TEST):
        assert len(chem)==12
        assert np.all((chem[:,:,None]==np.arange(N)).mean(0)==1/N)
        for i in range(N):
            for j in range(i+1,N):
                pair=np.bincount(chem[:,i]*N+chem[:,j],minlength=N*N).reshape(N,N)
                assert np.array_equal(pair,np.ones((N,N),int)-np.eye(N,dtype=int))
    rows=[]
    for x in records:
        v,s,seed=x['view'],x['sampler'],x['seed']
        path=root/f'{v}-{s}-{seed}'
        record_path=path.with_suffix('.json');weight_path=path.with_suffix('.npz')
        assert json.loads(record_path.read_text())==x
        assert x['train_chemistries']==TRAIN.tolist() and x['test_chemistries']==TEST.tolist()
        assert x['totals']['primitive_transition_slots']==x['updates']*x['batch']*T
        w=dict(np.load(weight_path,allow_pickle=False))
        # Re-run native fresh evaluations; rollout independently scalar-checks every outcome.
        replay=evaluate(w,v,seed+100000,512)
        assert replay==x['checkpoints'][-1]['evaluation'], (v,s,seed,'fresh-replay')
        all_tasks=sample_tasks(ALL,512,np.random.default_rng(seed+200000),False)
        all_eval=rollout(w,all_tasks,v,verify=True)
        all_eval['lookup_reference']=lookup_reference(all_tasks)
        assert all_eval==x['uniform_bijection_evaluation'], (v,s,seed,'uniform-replay')
        probe=binding_probe(w,v)
        assert np.isclose(probe['exact_no_history_train_score'],1/N,atol=1e-7)
        assert np.isclose(probe['exact_no_history_heldout_score'],1/N,atol=1e-7)
        original=x['checkpoints'][-1]['binding_probe']
        for key in ('matching','mismatching','selective_delta','matching_target_by_label',
                    'mismatching_target_by_label','no_history_target_by_label'):
            np.testing.assert_allclose(probe[key],original[key],atol=1e-6,rtol=1e-6)
        row=dict(view=v,sampler=s,seed=seed,record_sha256=digest(record_path),
                 weight_sha256=digest(weight_path),initial_hash=x['initial_hash'],
                 primitive_slots=x['totals']['primitive_transition_slots'],
                 fresh_action_proposals=x['totals']['fresh_action_proposals'],
                 evaluation_replay_verified=True,probe_replay_verified=True,
                 stratified_binding=stratified_binding(w,v),
                 evaluations=dict(fresh_train=replay['fresh_train'],heldout=replay['heldout'],uniform=all_eval))
        rows.append(row)
    aggregates={}
    for v,s in MODES:
        q=[r for r in rows if (r['view'],r['sampler'])==(v,s)]
        b={}
        for kind in ('favorite','nonfavorite'):
            b[kind]={k:float(np.mean([r['stratified_binding'][kind][k] for r in q]))
                     for k in ('prior','matching','mismatching','selective_delta')}
            b[kind]['cases']=sum(r['stratified_binding'][kind]['cases'] for r in q)
        metrics={}
        for name in ('fresh_train','heldout','uniform'):
            e=[r['evaluations'][name] for r in q]
            metrics[name]=dict(score=float(np.mean([r['score'] for r in e])),
                               paired_seed_scores=[r['score'] for r in e],
                               observed_target_accuracy=sum(r['previously_observed_target_hits'] for r in e)/sum(r['previously_observed_target_cases'] for r in e),
                               unobserved_target_accuracy=sum(r['unobserved_target_hits'] for r in e)/sum(r['unobserved_target_cases'] for r in e),
                               early=float(np.mean([r['early'] for r in e])),late=float(np.mean([r['late'] for r in e])),
                               mean_unique_labels=float(np.mean([r['mean_unique_labels'] for r in e])),
                               all_labels_fraction=sum(r['all_labels_observed'] for r in e)/sum(r['episodes'] for r in e),
                               label_frequency=(np.sum([r['label_counts'] for r in e],axis=0)/(T*sum(r['episodes'] for r in e))).tolist(),
                               lookup_score=float(np.mean([r['lookup_reference']['score'] for r in e])))
        aggregates[f'{v}-{s}']=dict(stratified_binding=b,evaluation=metrics)
    return dict(method='post-hoc replay and outcome-controlled one-event favorite-stratified probes',
                platform=platform.platform(),numpy=np.__version__,source_sha256=digest(HERE/'run.py'),
                summary_sha256=digest(summary_path),verified_saved_policies=len(rows),
                uniform_marginals_verified=True,aggregates=aggregates,rows=rows)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--results',type=Path,default=FOLLOWUP/'results/internal_history_balanced/results')
    p.add_argument('--out',type=Path,default=FOLLOWUP/'history_balanced_audit.json');args=p.parse_args()
    z=audit(args.results);args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(z,indent=2)+'\n')
    for arm,r in z['aggregates'].items():
        print(arm,r['evaluation']['heldout']['score'],r['stratified_binding'])
