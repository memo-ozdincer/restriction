import gzip,json,collections,sys,random
from pathlib import Path
P=Path(__file__).resolve().parent
PRIOR=P.parents[1]/'moonshot_council_20261203/reuse_construction_pilot'
def comm(a,b):return a[0]!=b[1] and b[0]!=a[1]
def wins(seq):
 for i in range(len(seq)):
  s=set(seq[i]);selected=[i];skipped=[];contiguous=True
  for j in range(i+1,min(len(seq),i+64)):
   g=seq[j]
   if len(s|set(g))<=8 and all(comm(g,z) for z in skipped):
    s.update(g);selected.append(j)
   else:skipped.append(g)
  yield selected,sorted(s)
if __name__=='__main__':
 rows=[];stats={}
 for n in [8,16,32,64]:
  ds=json.load(gzip.open(PRIOR/f'strong{n}.json.gz'))['rows'];cnt=collections.Counter();cont=collections.Counter();example=[]
  for root,r in enumerate(ds):
   seq=r['global_vector_seq'];assert len(seq)==r['global_vector_len']
   for ids,s in wins(seq):
    cnt[(len(s),len(ids))]+=1
    contiguous=ids==list(range(ids[0],ids[-1]+1));cont[(len(s),len(ids))]+=int(contiguous)
    if len(ids)>=10:example.append(dict(n=n,root=root,ids=ids,support=s,seq=[seq[j] for j in ids]))
  stats[n]=dict(total=len(ds),maxlen=max(l for k,l in cnt),num10plus=len(example),num12plus=sum(r['ids'].__len__()>=12 for r in example),counts={f'{k}-{l}':v for (k,l),v in cnt.items()},contiguous={f'{k}-{l}':v for (k,l),v in cont.items()})
  rows+=example
  print(n, 'total',sum(cnt.values()),'max',stats[n]['maxlen'],'>=10',len(example),'>=12',stats[n]['num12plus'],flush=True)
 (P/'census.json').write_text(json.dumps(dict(stats=stats,opportunities=rows)))
