import os,sys,json,hashlib,time
from pathlib import Path
import numpy as np
DEFAULT=Path('/Users/memoozdincer/Documents/hello123/game')
ROOT=Path(os.environ.get('PINBALL_ROOT',str(DEFAULT if DEFAULT.exists() else Path(__file__).resolve().parent/'source_snapshot')))
sys.path.insert(0,str(ROOT/'python'))
from pseudo_hill.pinball_start_distribution import Course,HOLD,HIDDEN,stream,rollout
P=Path(__file__).resolve().parent;RUN=ROOT/'runs/pinball-long-switch-01';OLD=ROOT/'runs/pinball-long-starts-01';CUTS=(80,160,240,320,400,480)

def execute(c, early, late, noise, schedules, record=False):
    pop,n=len(schedules),noise.shape[1];s=c.initial(pop*n);wins=np.zeros((pop,n),bool);first=np.full((pop,n),-1,int);a=np.zeros((pop*n,6));hist=[];acts=[]
    weights=np.array([early,late]);w1=weights[:,:6*HIDDEN].reshape(2,6,HIDDEN);w2=weights[:,6*HIDDEN:].reshape(2,HIDDEN+1,2)
    for frame in range(c.c.horizon):
        if frame%HOLD==0:
            k=np.array([i if frame<t else j for i,j,t in schedules]); obs=c.observation(s)[:,:5].reshape(pop,n,5)
            h=np.tanh(obs@w1[k,:5]+w1[k,None,5]);out=np.tanh(h@w2[k,:HIDDEN]+w2[k,None,HIDDEN]+noise[frame//HOLD]);a[:,:2]=out.reshape(-1,2)
            if record:acts.append(out.copy())
        if record:hist.append(s.reshape(pop,n,7).copy())
        s,_,_=c.advance(s,a);now=c.success(s).reshape(pop,n);first[now&~wins]=frame+1;wins|=now
    if record:hist.append(s.reshape(pop,n,7).copy())
    return wins,first,np.array(hist) if record else None,np.array(acts) if record else None

def main():
 t=time.time();c=Course();out=[];selected=[];schedules=[(0,0,0),(1,1,0)]+[(a,1-a,cut) for a in (0,1) for cut in CUTS]
 for seed in range(617001,617009):
    path=RUN/f'{seed}-fixed60.json';data=json.loads(path.read_text());noise=stream(seed,102).normal(0,.45,(c.c.horizon//HOLD,128,2))
    for e,l in [(150,200),(60,150)]:
        w0=np.array(data[str(e)]['weights']);w1=np.array(data[str(l)]['weights']);diag,_=rollout(c,np.array([w0,w1]),np.tile(c.start,(128,1)),noise)
        win,first,_,_=execute(c,w0,w1,noise,schedules);assert np.array_equal(win[:2],diag) and diag.sum(axis=1).tolist()==[data[str(e)]['wins'],data[str(l)]['wins']]
        ff=~win[0]&~win[1];ss=win[0]&win[1];cases=[];union=np.zeros(128,bool)
        for k,(a,b,cut) in enumerate(schedules[2:],2):
            rescue=ff&win[k];damage=ss&~win[k];union|=rescue
            cases.append(dict(direction=f'{[e,l][a]}->{[e,l][b]}',cut=cut,wins=int(win[k].sum()),both_fail_rescue=np.flatnonzero(rescue).tolist(),both_win_damage=np.flatnonzero(damage).tolist()))
            # save one full actual trajectory example per pair and seed, first cut in fixed order
            if rescue.any() and not any(x['seed']==seed and x['pair']==[e,l] for x in selected):
                j=int(np.flatnonzero(rescue)[0]);w,f,st,act=execute(c,w0,w1,noise[:,j:j+1,:],[schedules[0],schedules[1],schedules[k]],record=True)
                assert w[:,0].tolist()==[False,False,True];replay=c.replay(np.repeat(np.pad(act[:,2,0],((0,0),(0,4))),HOLD,axis=0));assert replay['won']
                selected.append(dict(seed=seed,pair=[e,l],test_index=j,cut=cut,direction=cases[-1]['direction'],first_hit=f[:,0].tolist(),states=st[:, :, 0,:].tolist(),controls=act[:,:,0,:].tolist()))
        out.append(dict(seed=seed,pair=[e,l],source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),diagonal_wins=diag.sum(axis=1).tolist(),both_failed=int(ff.sum()),both_succeeded=int(ss.sum()),distinct_rescued=int(union.sum()),cases=cases));print(seed,e,l,diag.sum(axis=1).tolist(),int(ff.sum()),int(union.sum()),flush=True)
 source={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'python/pseudo_hill/pinball.py',ROOT/'python/pseudo_hill/pinball_native.cpp',ROOT/'python/pseudo_hill/pinball_start_distribution.py',ROOT/'courses/pinball-hard/course.json',RUN/'study.py']}
 (P/'results.json').write_text(json.dumps(dict(source_root=str(ROOT),source_sha256=source,wall_seconds=time.time()-t,rows=out),indent=2));import gzip
 with gzip.open(P/'examples.json.gz','wt') as f:json.dump(selected,f,separators=(',',':'))
if __name__=='__main__':main()
