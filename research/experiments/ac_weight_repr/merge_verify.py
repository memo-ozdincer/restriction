import merge_loop as m
from pathlib import Path
import numpy as np,hashlib,json
P=Path(__file__).parent
def main():
    m.setup();rdir=P/'merge_results';d=[json.loads(f.read_text()) for f in sorted(rdir.glob('*-*.json'))]
    assert len(d)==40
    hard=[r['root'] for r in m.BANK if r['split']=='train' and r['label']!='moderate'];moderate=[r['root'] for r in m.BANK if r['split']=='train' and r['label']=='moderate']
    schedule_hash={}
    for s in m.SEEDS:
        for c in m.CONT:
            rr=[r for r in d if r['seed']==s and r['continuation']==c]
            assert len(rr)==5 and len({r['initial_hash'] for r in rr})==1
            assert rr[0]['initial_hash']==m.init(s).digest()
            hh=hashlib.sha256()
            for u in range(m.STEPS):
                rg=np.random.default_rng([s,c,u,0]);hs=rg.choice(hard,4);ms=rg.choice(moderate,4)
                hh.update(np.r_[hs[:2],ms[:2],hs[2:],ms[2:]].astype(np.int32).tobytes())
            schedule_hash[f'{s}-{c}']=hh.hexdigest()
            for r in rr:
                z=r['counters'];assert z['padded']==14745600
                assert z['active']<=z['padded'] and z['verified_moves']<=z['active']
                assert z['wins']<=m.STEPS*8*m.GROUP
                assert z['merges']==(9 if r['mode']=='periodic_reset' else 0)
                assert z['resets']==(0 if r['mode']=='full' else 18 if r['mode'] in ('isolated_reset','periodic_reset') else 9)
                assert z['updates']<=900*(1 if r['mode'].startswith('full') else 2)
    roots=np.repeat(m.SETS['test_canonical_nonrep'],4).astype(np.int32);out=[]
    for r in d:
        s,c,mode=[r[k] for k in ('seed','continuation','mode')]
        arms=[('a','central' if mode=='periodic_reset' else 'a')]
        if mode=='isolated_reset':arms.extend([('b','b'),('mid','weight_mean')])
        for fname,arm in arms:
            p=m.init(s)
            with np.load(rdir/f'{s}-{c}-{mode}-{fname}.npz') as z:p.w=[z[f'w{i}'].copy() for i in range(4)]
            # Recompute exact all-root values on local host.
            tab=m.exact(m.probs(p));err=max(abs(x['success']-y['success']) for x,y in zip(tab['roots'],r['evalu'][arm]['roots']))
            assert err<2e-5,(s,c,mode,arm,err)
            rr=m.base.rollout([p],roots,roots.copy(),[[]]*len(roots),m.H,np.random.default_rng([s,c,777]))
            out.append(dict(seed=s,continuation=c,mode=mode,arm=arm,expected_wins=tab['groups']['test_canonical_nonrep']['success']*len(roots),wins=int(rr['won'].sum()),trials=len(roots),calls=rr['calls'],verified_moves=rr['replay_moves'],max_exact_error=err))
            print(s,c,mode,arm,int(rr['won'].sum()),len(roots),flush=True)
    (P/'merge_verify.json').write_text(json.dumps(dict(schedule_hash=schedule_hash,rows=out),indent=2))
if __name__=='__main__':main()
