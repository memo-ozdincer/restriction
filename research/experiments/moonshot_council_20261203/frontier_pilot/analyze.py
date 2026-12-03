"""Scalar, independent exact verification of every recorded frozen grid."""
import argparse,json,statistics,math
from pathlib import Path
from data import valid,singles,solve

def diagnostics(g,clues,n,br,bc):
 groups=[[r*n+c for c in range(n)] for r in range(n)]+[[r*n+c for r in range(n)] for c in range(n)]+[[ (r+dr)*n+c+dc for dr in range(br) for dc in range(bc)] for r in range(0,n,br) for c in range(0,n,bc)]
 invalid=[sum(len({g[i] for i in grp})!=n for grp in groups[a:a+n]) for a in (0,n,2*n)]
 blank=[i for i,v in enumerate(clues) if not v];given_conflict=0;blank_conflict=0
 for i in blank:
  peers={j for grp in groups if i in grp for j in grp if j!=i}
  if any(clues[j] and g[j]==g[i] for j in peers):given_conflict+=1
  if any(not clues[j] and g[j]==g[i] for j in peers):blank_conflict+=1
 return dict(row_col_box_bad=invalid,blank_count=len(blank),given_conflict=given_conflict,blank_conflict=blank_conflict)
def main():
 p=argparse.ArgumentParser();p.add_argument('--banks',required=True);p.add_argument('--result',required=True);p.add_argument('--out',required=True);args=p.parse_args()
 b=json.loads(Path(args.banks).read_text());j=json.loads(Path(args.result).read_text());summary={'metadata':j['metadata'],'arms':{}}
 for arm,a in j['arms'].items():
  h=a['history'];r={'train':{},'eval':{}}
  for start,end in [(0,100),(500,600),(600,700),(1100,1200)]:
   sl=h[start:end]
   if not sl:continue
   r['train'][f'{start}:{end}']=dict(success=sum(x['success'] for x in sl),mixed=sum(x['mixed'] for x in sl),greedy=sum(x['greedy'] for x in sl),proposals=len(sl)*48*64,roots=len(sl)*48)
  for key,trace in a['eval'].items():
   pan=b['data'][key];clues=pan['boards'];n,br,bc=pan['n'],pan['br'],pan['bc']
   all_grids=[[] for i in range(32)]
   all_ok=[[] for i in range(32)]
   for batch in trace:
    for t,z in enumerate(batch):
     assert t+1==z['tick']
     all_grids[t].extend(z['grid']);all_ok[t].extend(z['valid'])
   for t in range(32):
    assert len(all_grids[t])==len(clues)
    assert all(valid(g,c,n,br,bc)==ok for g,c,ok in zip(all_grids[t],clues,all_ok[t]))
   cols={str(t+1):sum(v) for t,v in enumerate(all_ok)}
   ever=[any(ok[i] for ok in all_ok) for i in range(len(clues))];native4=all_ok[3];last=all_ok[-1]
   rec=dict(n=len(clues),tick_valid=cols,ever=sum(ever),lost_from_4=sum(x and not y for x,y in zip(native4,last)),classical_singles=sum(x['singles_valid'] for x in b['classical'][key]),final_singles_stall=sum(x and not y['singles_valid'] for x,y in zip(last,b['classical'][key])))
   for tick in [1,4,8,16,32]:
    di=[diagnostics(g,c,n,br,bc) for g,c in zip(all_grids[tick-1],clues)];total=sum(x['blank_count'] for x in di)
    rec[f'error_tick{tick}']=dict(given_conflict_frac=sum(x['given_conflict'] for x in di)/total,blank_peer_conflict_frac=sum(x['blank_conflict'] for x in di)/total,mean_invalid_groups=[statistics.mean(x['row_col_box_bad'][i] for x in di) for i in range(3)])
   # First valid singles-stalled if any; otherwise first invalid but with zero given conflicts.
   witnesses=[i for i,x in enumerate(last) if x and not b['classical'][key][i]['singles_valid']]
   if not witnesses:witnesses=[i for i,x in enumerate(last) if not x and diagnostics(all_grids[-1][i],clues[i],n,br,bc)['given_conflict']==0]
   if not witnesses:witnesses=[i for i,x in enumerate(last) if not x]
   idx=(witnesses or [0])[0]
   ans,_=solve(clues[idx],n,br,bc,1)
   rec['witness']=dict(idx=idx,clues=clues[idx],answer=ans[0],classical=b['classical'][key][idx],ticks={str(t):dict(grid=all_grids[t-1][idx],valid=all_ok[t-1][idx],**diagnostics(all_grids[t-1][idx],clues[idx],n,br,bc)) for t in [1,4,8,16,32]})
   r['eval'][key]=rec
  summary['arms'][arm]=r
 Path(args.out).write_text(json.dumps(summary,indent=2)+'\n')
if __name__=='__main__':main()
