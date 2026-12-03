import argparse,json,hashlib
from pathlib import Path
import numpy as np
def power(f,p):
    # Independent scalar walk: no training module imported.
    y=np.empty_like(f)
    for j,row in enumerate(f):
        for i in range(len(row)):
            q=i
            for _ in range(p):q=int(row[q])
            y[j,i]=q
    return y
def verify(root):
    summary={}
    for pth in root.iterdir():
        if not pth.is_dir() or not (pth/'report.json').exists():continue
        rep=json.loads((pth/'report.json').read_text());history=json.loads((pth/'history.json').read_text())
        with np.load(pth/'raw.npz') as d:
            count=0
            for k in d.files:
                if not k.endswith('_f'):continue
                prefix=k[:-2];f=d[k];y=d[prefix+'_y'];a=d[prefix+'_actions'];r=d[prefix+'_rewards']
                assert np.array_equal(y[0],power(f,1));assert np.array_equal(y[1],power(f,2))
                assert np.array_equal(r,(a==y[:,:,None]).all(-1));count+=int(r.size)
                adv=d[prefix+'_adv'];r=r.astype(float);m=r.mean(-1,keepdims=True)
                if rep['mode']=='conjunction':
                    q=m[0]*m[1];dd=np.sqrt(q*(1-q))+1e-8;ex=np.stack((m[1]*(r[0]-m[0])/dd,m[0]*(r[1]-m[1])/dd))
                else:
                    ex=(r-m)/(np.sqrt(m*(1-m))+1e-8)
                    t=int(prefix)
                    if rep['mode']=='staged' and t<rep['steps']//2:ex[0]=0
                    elif rep['mode']=='alternating':ex[1-t%2]=0
                assert np.allclose(adv,ex,atol=2e-6,rtol=2e-6)
        with np.load(pth/'eval.npz') as d:
            labels=0
            for k in d.files:
                if not k.endswith('_f'):continue
                base=k[:-2];f=d[k]
                if base.endswith('-pair'):
                    p=2;assert np.array_equal(power(f,p),d[base+'_y']);assert np.array_equal(power(d[base+'_g'],p),d[base+'_yy'])
                    assert ((d[base+'_pa']==d[base+'_y']).all(-1)&(d[base+'_pb']==d[base+'_yy']).all(-1)).sum()==rep['eval'][base];labels+=2*f.size
                else:
                    p=int(base.split('-')[1]);assert np.array_equal(power(f,p),d[base+'_y']);assert (d[base+'_pred']==d[base+'_y']).all(-1).sum()==rep['eval'][base];labels+=f.size
        for k,v in rep['sum'].items():assert sum(h[k] for h in history)==v
        summary[pth.name]={'raw_sampled_rewards':count,'eval_labels':labels,'report_and_history_reconciled':True}
    for seed in (42,43):
        reports=[json.loads((root/f'{m}-{seed}'/'report.json').read_text()) for m in ('independent','conjunction','staged','alternating')]
        for k in ('init_sha','data_sha','uniform_sha','physical_proposals','block_node_ticks','decoder_pair_ticks','attention_pair_ticks'):
            assert len({r[k] for r in reports})==1,k
    (root/'verified.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(summary)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('root',type=Path);args=a.parse_args();verify(args.root)
