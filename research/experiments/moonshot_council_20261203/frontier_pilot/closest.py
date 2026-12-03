"""Posthoc exact solver oracle only: all-loop closest-grid and error structure audit."""
import argparse,json,statistics
from pathlib import Path
from collections import Counter
from data import valid,solve,singles
from analyze import diagnostics

def groups(n,br,bc):
 return [[r*n+c for c in range(n)] for r in range(n)]+[[r*n+c for r in range(n)] for c in range(n)]+[[(r+dr)*n+c+dc for dr in range(br) for dc in range(bc)] for r in range(0,n,br) for c in range(0,n,bc)]

def fill_min(clues,n,br,bc):
 gs=groups(n,br,bc);out=list(clues);singleton=0
 for i,v in enumerate(clues):
  if not v:
   cand=set(range(1,n+1))-{clues[j] for g in gs if i in g for j in g if clues[j]}
   assert cand
   out[i]=min(cand);singleton+=len(cand)==1
 return out,singleton

def audit(g,c,s,n,br,bc):
 wrong=[i for i,(p,q) in enumerate(zip(g,s)) if p!=q]
 cnt=Counter((s[i],g[i]) for i in wrong)
 balanced=Counter(s[i] for i in wrong)==Counter(g[i] for i in wrong)
 reciprocal=sum(min(cnt[v,w],cnt[w,v]) for v,w in cnt)
 gs=groups(n,br,bc)
 return dict(wrong=len(wrong),wrong_cells=[dict(row=i//n+1,col=i%n+1,should=s[i],got=g[i]) for i in wrong],
             global_wrong_digit_histogram_balanced=balanced,reciprocal_swap_cells=reciprocal,
             invalid_groups_with_missing_duplicate=[dict(kind=('row','col','box')[k//n],index=k%n+1,
              missing=sorted(set(range(1,n+1))-{g[i] for i in grp}),duplicate=sorted(v for v,count in Counter(g[i] for i in grp).items() if count>1))
              for k,grp in enumerate(gs) if len({g[i] for i in grp})!=n],
             **diagnostics(g,c,n,br,bc))

def main():
 p=argparse.ArgumentParser();p.add_argument('--banks',required=True);p.add_argument('--result',required=True);p.add_argument('--out',required=True);a=p.parse_args()
 banks=json.loads(Path(a.banks).read_text());data=json.loads(Path(a.result).read_text());result={}
 for key in ('hold6_stall','public9'):
  panel=banks['data'][key];n,br,bc=(panel[x] for x in ('n','br','bc'));clues=panel['boards'];answers=[solve(c,n,br,bc,1)[0][0] for c in clues]
  oracle_stats=[]
  for c,s in zip(clues,answers):
   local,ns=fill_min(c,n,br,bc);pg,_=singles(c,n,br,bc);prop,ns2=fill_min(pg,n,br,bc)
   assert all(not v or v==s[i] for i,v in enumerate(pg))
   oracle_stats.append(dict(initial_singletons=ns,filled_by_singles=sum(bool(v) and not c[i] for i,v in enumerate(pg)),
                   min_given_wrong=sum(v!=p for v,p in zip(local,s)),min_after_singles_wrong=sum(v!=p for v,p in zip(prop,s))))
  res=dict(local_rule=oracle_stats,arms={})
  for arm,r in data['arms'].items():
   all_grids=[[] for _ in range(32)]
   for batch in r['eval'][key]:
    for t,z in enumerate(batch):all_grids[t].extend(z['grid'])
   best=[]
   for i,(c,s) in enumerate(zip(clues,answers)):
    wrong,tick=min((sum(x!=y for x,y in zip(all_grids[t][i],s)),t) for t in range(32))
    best.append(dict(row=i,tick=tick+1,wrong=wrong,final_wrong=sum(x!=y for x,y in zip(all_grids[31][i],s))))
   selected=min(best,key=lambda x:(x['wrong'],x['row'],x['tick']));i=selected['row'];t=selected['tick']-1;g=all_grids[t][i];c=clues[i];s=answers[i]
   res['arms'][arm]=dict(all_best=best,near_counts={str(k):sum(x['wrong']<=k for x in best) for k in [1,2,4,8]},
    witness=dict(**selected,clues=c,answer=s,pred=g,local=oracle_stats[i],**{k:v for k,v in audit(g,c,s,n,br,bc).items() if k!='wrong'}),
    mean_min_wrong=statistics.mean(x['wrong'] for x in best),mean_final_wrong=statistics.mean(x['final_wrong'] for x in best))
  result[key]=res
 Path(a.out).write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
