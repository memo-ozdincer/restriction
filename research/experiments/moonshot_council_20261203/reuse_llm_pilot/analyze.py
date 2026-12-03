import json,statistics,argparse
from pathlib import Path

def both(rows,i):return all(rows[k] for k in i)

def main():
 p=argparse.ArgumentParser();p.add_argument('--frozen',required=True);p.add_argument('--early',required=True);p.add_argument('--out',required=True);a=p.parse_args()
 j=json.loads(Path(a.frozen).read_text());e=json.loads(Path(a.early).read_text());fams={f['id']:f for f in j['families']};out=dict(frozen={},early={})
 for L in (4,8):
  bs=[b for b in j['batches'] if fams[b['ids'][0][0]]['length']==L];r={}
  r['prefix_correct_by_tick']=[sum(x[t]==y for b in bs for x,y in zip(b['prefix']['pred'],b['mids'])) for t in range(8)]
  for arm in ('hard','oracle_mid','raw','norm_raw','norm_ln','soft','norm_soft','full'):
   rows=[(tuple(i),x[-1]==y) for b in bs for i,x,y in zip(b['ids'],b[arm]['pred'],b['target'])]
   r[arm]=dict(correct=sum(ok for _,ok in rows),complete_families=sum(all(ok for i,ok in rows if i[0]==f) for f in set(i[0] for i,_ in rows)))
  r['raw_norm']=[min(v for b in bs for v in b['norm']['raw']),max(v for b in bs for v in b['norm']['raw'])]
  # Deterministic same-target history compatibility failures.
  cases=[]
  for b in bs:
   for i in range(0,len(b['ids']),4):
    ids=b['ids'][i:i+4];yy=b['target'][i:i+4];assert yy[:2]==yy[2:]
    vals=[b['raw']['pred'][k][-1]==b['target'][k] for k in range(i,i+4)]
    if vals[:2]!=vals[2:]:
     cases.append(dict(family=ids[0][0],prefix=[b['prefix']['pred'][b['prefix_map'][k]][-1] for k in (i,i+2)],expected=yy,
        pred={arm:[b[arm]['pred'][k][-1] for k in range(i,i+4)] for arm in ('hard','raw','norm_raw','norm_ln','soft','norm_soft','full')},norm=[b['norm']['raw'][b['prefix_map'][k]] for k in (i,i+2)]))
  r['history_divergent_count']=len(cases);r['first_history_witness']=cases[0] if cases else None;out['frozen'][str(L)]=r
 for L in (4,8):
  for t in ((1,2) if L==4 else (3,4)):
   rec=[b for b in e['records'] if b['prefix_t']==t and fams[b['ids'][0][0]]['length']==L]
   for stop in (8,16-t):
    r=dict(roots=sum(len(b['mids']) for b in rec),prefix_wrong=sum(x[t-1]!=y for b in rec for x,y in zip(b['prefix']['pred'],b['mids'])))
    all_rows=[];witness=[];unique=[];raw_only_single=[]
    for b in rec:
     n=len(b['ids']);valid={arm:[x[stop-1]==y for x,y in zip(b[arm]['pred'],b['target'])] for arm in ('hard','raw','norm_raw','soft','norm_soft')}
     for k in range(0,n,2):
      pi=b['prefix_map'][k];assert pi==b['prefix_map'][k+1]
      wrong=b['prefix']['pred'][pi][t-1]!=b['mids'][pi];pair=[k,k+1]
      data=dict(family=b['ids'][k][0],history=b['ids'][k][1],wrong_prefix=wrong,mid=b['mids'][pi],prefix_pred=b['prefix']['pred'][pi][t-1],
         prefix_correct_prob=b['prefix']['correct_prob'][pi][t-1],target=b['target'][k:k+2],raw_norm=b['norm'][pi],
         both={arm:both(valid[arm],pair) for arm in valid},
         outcomes={arm:[b[arm]['pred'][i][stop-1] for i in pair] for arm in valid},
         correct={arm:sum(valid[arm][i] for i in pair) for arm in valid})
      all_rows.append(data)
      if wrong and data['both']['raw']:
       witness.append(data)
       if not any(data['both'][arm] for arm in ('hard','soft','norm_soft')):unique.append(data)
      if wrong:
       for i in pair:
        if valid['raw'][i] and not any(valid[a][i] for a in ('hard','soft','norm_soft')):
         raw_only_single.append(dict(family=b['ids'][i][0],history=b['ids'][i][1],suffix=b['ids'][i][2],target=b['target'][i],raw=b['raw']['pred'][i][stop-1],prefix_pred=data['prefix_pred'],expected_mid=data['mid']))
    r['correct']={arm:sum(x['correct'][arm] for x in all_rows) for arm in ('hard','raw','norm_raw','soft','norm_soft')}
    r['both_wrong_prefix']={arm:sum(x['wrong_prefix'] and x['both'][arm] for x in all_rows) for arm in ('hard','raw','norm_raw','soft','norm_soft')}
    r['raw_wrong_both']=witness;r['raw_unique_both']=unique;r['raw_unique_single']=raw_only_single
    r['raw_unique_family_count']=len(set(x['family'] for x in unique));out['early'][f'{L}/prefix{t}/suffix{stop}']=r
 Path(a.out).write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
