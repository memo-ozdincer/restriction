from boxoban_followup import *
import boxoban_local as loc

def parse_all():
    rows=[]
    for chunk in (P/'boxoban_test.txt').read_text().split(';')[1:]:
        x=chunk.splitlines();i=int(x[0]);ss=x[1:11];s=''.join(ss);fl=set(i for i,z in enumerate(s) if z!='#');go=tuple(i for i,z in enumerate(s) if z in '.+*');bo=tuple(i for i,z in enumerate(s) if z in '$*');p=next(i for i,z in enumerate(s) if z in '@+');assert len(go)==len(bo)==4;rows.append((i,fl,go,bo,p,ss))
    return rows

def main():
 t=time.time();allb=parse_all();used=set(x[0] for x in parse());av=[x for x in allb if x[0] not in used];bs=[av[i] for i in np.random.default_rng(20261204).choice(len(av),32,replace=False)];tabs=[htables(b[1],b[2],10) for b in bs];cls={};sub=[];subtab=[];solvers={}
 for b,tab in zip(bs,tabs):
  r=graph(b,tab[1],'nonincrease',10000);cls[b[0]]=r
  if not r['solved'] and r['exhausted']:sub.append(b);subtab.append(tab)
 print('disjoint ids',len(bs),'qualifying',len(sub),[b[0] for b in sub],flush=True)
 # Save unconditioned classification before any policy outcomes.
 (P/'boxoban_disjoint_classification.json').write_text(json.dumps(dict(ids=[b[0] for b in bs],classified=cls,qualified=[b[0] for b in sub]),indent=2))
 if len(sub)>8:print('too many, do not inspect outcomes',flush=True);return
 U=np.random.default_rng(55607).random((80,4*len(sub)));loc.UNIFORM={b[0]:U[:,i*4:(i+1)*4] for i,b in enumerate(sub)};look={}
 for b,tab in zip(sub,subtab):
  if time.time()-t>50:print('control timed budget exhausted; no outcomes',flush=True);return
  solvers[b[0]]=astar(b,tab[1],20000);look[b[0]]=loc.rollout_local(b,tab[1],8,0,4);print('control',b[0],look[b[0]]['wins'],solvers[b[0]].get('solved'),flush=True)
 raw={};res={}
 for k in ('model-fixed-43','model-noise-44'):
  if not sub:continue
  w=load(MODELS/(k[6:]+'.json'));r=run2(sub,subtab,k,w,6,4,55607);raw[k]=r;res[k]={b[0]:sum(x['won'] for x in r if x['level']==b[0]) for b in sub};print(k,res[k],flush=True)
 (P/'boxoban_disjoint.json').write_text(json.dumps(dict(seconds=time.time()-t,ids=[b[0] for b in bs],qualified=[b[0] for b in sub],control=look,oracle=solvers,models=res,raw=raw),indent=2))
if __name__=='__main__':main()
