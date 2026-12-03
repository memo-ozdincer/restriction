"""Independent scalar certificate audit against original official atomic records."""
import argparse,json,re,statistics
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument('--artifacts',required=True);p.add_argument('--raw',required=True);p.add_argument('--out',required=True);a=p.parse_args()
 A=Path(a.artifacts);j=json.loads(Path(a.raw).read_text());tokens=json.loads((A/'vocab.json').read_text());tokens=tokens if '<pad>' in tokens else ['<pad>']+tokens;ind={t:i for i,t in enumerate(tokens)}
 table={}
 for row in json.loads((A/'train.json').read_text()):
  if row['type']!='atomic':continue
  e,r=re.findall(r'<[^>]+>',row['input_text']);target=re.findall(r'<[^>]+>',row['target_text'])[-2]
  key=(ind[e],ind[r]);assert key not in table;table[key]=ind[target]
 assert len(table)==2000
 exact={}
 for row in j['atomic']:
  key=(row['entity'],row['relation']);assert key not in exact and row['target']==table[key];exact[key]=row['pred']
 assert set(exact)==set(table)
 depths=[sum(v[d]==table[k] for k,v in exact.items()) for d in range(8)];assert depths==j['counts']
 d=j.get('certified_depth');assert d is not None and depths[d-1]==2000 and not j['alternate_shape_check']['mismatches']
 counts={}
 for s in j['streams']:
  q=s['start'];actual=s['start'];oracle=[];memo=[]
  for r in s['ops']:
   q=table[q,r];actual=exact[actual,r][d-1];oracle.append(q);memo.append(actual)
  assert oracle==memo==s['exact_path']==s['model_path'] and s['full_exact']
  counts[str(s['length'])]=counts.get(str(s['length']),0)+1
 result=dict(independent_atomic_counts=depths,all_unique_keys=len(exact),depth=d,stream_counts=counts,
     total_verified_trajectory_steps=sum(s['length'] for s in j['streams']),
     min_logit_margin_by_depth=[min(r['margin'][d] for r in j['atomic']) for d in range(8)],
     median_logit_margin_by_depth=[statistics.median(r['margin'][d] for r in j['atomic']) for d in range(8)])
 Path(a.out).write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
