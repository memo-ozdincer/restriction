import argparse,copy,hashlib,json,multiprocessing as mp,time
from pathlib import Path
import numpy as np
import run as r, trajectory as t, fork as f, baseline as b
orig_grad=r.reg_grad
def reg(w,ca,eps,mode):
    return t.reg_grad(w,ca,eps,mode) if mode=='trajectory' else orig_grad(w,ca,eps,mode)
r.MODES=('temporal','jacobian','consistency','trajectory');r.reg_grad=reg
def branch(tab,state,si,end,old,cal,mode,strength,out):
    lam=min(100.,strength*max(.01,cal['mean_rl_norm'])/max(cal['mean_reg_norm'][mode],1e-12));st=state;ct=r.train(tab,st,si,end,mode,lam)
    base=old['branches']['ordinary']['counts'];assert all(ct[k]==base[k] for k in ('attempts','forward_node_ticks','backward_node_ticks','task_sha256','draw_sha256'))
    ev=f.eval_all(tab,st[0]);assert all(ev[k]['bank_sha256']==old['branches']['ordinary']['eval'][k]['bank_sha256'] for k in ev if 'bank_sha256' in ev[k])
    Path(out).write_text(json.dumps(dict(lam=lam,counts=ct,weights=f.snap(st[0]),eval=ev),separators=(',',':'))+'\n')
    print(old['table']['id'],old['seed'],mode,strength,'lam',round(lam,5),'ood',round(ev['irregular-256']['registered']['exact'],3),flush=True)
def main(a):
    start=time.time();old=json.loads(Path(a.old).read_text());assert old['qualified'];tab=np.array(old['table']['operation']);state=f.params(tab,old['seed']);w,m,v,_=state
    ct=f.train(tab,state,1,old['config']['prefix'],False);assert ct==old['prefix_counts'] and b.digest(w,m,v)==old['fork'];assert f.snap(w)==old['prefix_weights']
    si=old['config']['prefix']+1;end=si+old['config']['suffix']-1;cal=r.calibrate(tab,state,si);jobs=[];outs={}
    ctx=mp.get_context('fork')
    for mode in r.MODES:
        for strength in (.25,1.):
            key=f'floor-{mode}-{strength:g}';out=str(Path(a.out).with_name(Path(a.out).stem+'-'+key+'.part'));outs[key]=out
            p=ctx.Process(target=branch,args=(tab,state,si,end,old,cal,mode,strength,out));p.start();jobs.append(p)
    for p in jobs:p.join();assert p.exitcode==0
    R=dict(table=old['table'],seed=old['seed'],fork=old['fork'],source_sha256=hashlib.sha256(Path(a.old).read_bytes()).hexdigest(),calibration=cal,branches={k:json.loads(Path(v).read_text()) for k,v in outs.items()},seconds=time.time()-start)
    Path(a.out).write_text(json.dumps(R,separators=(',',':'))+'\n')
    for fn in outs.values():Path(fn).unlink()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--old',required=True);p.add_argument('--out',required=True);main(p.parse_args())
