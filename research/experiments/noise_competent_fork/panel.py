import argparse,json,math,hashlib
from pathlib import Path
import numpy as np
from baseline import props
def features(p):
 return [p['cardinality'],p['commutative'],p['associativity'],p['idempotence'],p['output_entropy']/math.log2(p['cardinality']),bool(p['identity'])]
def main():
 p=argparse.ArgumentParser();p.add_argument('--prior',default='../noise_finite_operation_tables/table_summary.json');p.add_argument('--out',default='panel.json');a=p.parse_args()
 prior=json.loads(Path(a.prior).read_text());rows={r['properties']['sha256']:r for r in prior if r['width']==16 and r['properties']['cardinality'] in (3,4)}
 X=np.array([features(r['properties']) for r in rows.values()]);Y=np.array([r['metrics']['rl_noise']['irregular-256']-r['metrics']['rl']['irregular-256'] for r in rows.values()])
 mu=X.mean(0);sd=X.std(0);sd[sd==0]=1;Z=(X-mu)/sd;beta=np.linalg.solve(Z.T@Z+4*np.eye(Z.shape[1]),Z.T@(Y-Y.mean()));f=lambda p:float(Y.mean()+((np.array(features(p))-mu)/sd)@beta)
 cutoff=float(np.median([f(r['properties']) for r in rows.values()]));seen=set(rows);new=[]
 for C in (3,4):
  rng=np.random.default_rng(921811+C)
  for fam in ('iid','comm','idem'):
   for j in range(6):
    while True:
     t=rng.integers(C,size=(C,C))
     if fam!='iid':t=np.triu(t)+np.triu(t,1).T
     if fam=='idem':np.fill_diagonal(t,np.arange(C))
     prop=props(t)
     if prop['sha256'] not in seen:break
    seen.add(prop['sha256']);new.append(dict(id=len(new),family=fam,operation=t.tolist(),properties=prop,predicted_gain=f(prop),predicted_group='high' if f(prop)>cutoff else 'low'))
 Path(a.out).write_text(json.dumps(dict(prior_sha256=hashlib.sha256(Path(a.prior).read_bytes()).hexdigest(),predictor=dict(n=len(rows),alpha=4,mean=mu.tolist(),sd=sd.tolist(),beta=beta.tolist(),intercept=float(Y.mean()),cutoff=cutoff,prior_mse=float(np.mean((Z@beta+Y.mean()-Y)**2))),tables=new),indent=2)+'\n')
if __name__=='__main__':main()
