"""Independent symbolic replay of stored native reward actions, and NumPy final weight replay."""
import json,hashlib
import numpy as np
import run as rr
a=rr.a;aa=rr.aa;HERE=rr.HERE;SOURCE=rr.SOURCE
d=json.loads((HERE/'live_results.json').read_text());mismatches=[];checks=0
for arm,record in d['arms'].items():
    w=a.load_pt(HERE/(arm+'.pt'));assert a.digest(w)==record['final']
    for key,x in record['eval'].items():
        if key=='counterfactual':continue
        n,h,kind=key.split('-',2);n=int(n);h=int(h)
        z=a.eval_bank(w,n,h,kind,x['N'],'static')
        for k in ('correct','all_steps','traj_correct','no_wrap_correct','no_wrap_n','bank_sha256'):
            if x[k]!=z[k]:mismatches.append((arm,key,k,x[k],z[k]))
        checks+=1
    for key,n,h,kind,cuts in rr.BANKS:
        x,y=aa.bank(n,h,kind,rr.N,4);id=kind
        pred=np.concatenate([aa.forward(w,b,h,'rotate0') for b in np.array_split(x,4)]).argmax(-1)
        assert np.array_equal(y,np.asarray(record['split4'][id]['truth']))
        if not np.array_equal(pred,np.asarray(record['split4'][id]['pred'])):
            mismatches.append((arm,id,'split4_preds',int((pred!=np.asarray(record['split4'][id]['pred'])).sum())))
        assert hashlib.sha256(x.tobytes()+y.tobytes()).hexdigest()==record['split4'][id]['bank_sha256']
        checks+=1
    for row in record['audit']:
        truth=[]
        for keys,vals in zip(row['input_rows'],row['row_values']):
            f=dict(zip(keys[1:],vals));s=keys[0];p=[]
            for _ in range(row['h']):s=f[s];p.append(s)
            truth.append(p)
        assert truth==row['truth']
        y=np.array(truth)[:,-1,None];old=(np.array(row['old_actions'])==y);new=(np.array(row['new_actions'])==y);act=(np.array(row['actions'])==y)
        def mg(x):return (x.sum(1)>0)&(x.sum(1)<x.shape[1])
        e={'actual_mixed':mg(act).sum(),'old_mixed':mg(old).sum(),'new_mixed':mg(new).sum(),'actual_wins':act.sum(),'old_wins':old.sum(),'new_wins':new.sum(),'crossed_mixed_both_homogeneous':(mg(act)&~mg(old)&~mg(new)).sum(),'crossed_mixed_both_all_fail':(mg(act)&(old.sum(1)==0)&(new.sum(1)==0)).sum(),'cross_sample_only_success':(act&~old&~new).sum(),'cross_sample_only_failure':(~act&old&new).sum()}
        assert all(row[k]==v for k,v in e.items())
        checks+=1
z=dict(checks=checks,mismatches=mismatches)
(HERE/'live_audit.json').write_text(json.dumps(z,indent=2)+'\n')
print(z)
