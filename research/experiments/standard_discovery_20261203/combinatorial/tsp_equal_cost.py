from tsplib_transfer import *
def main():
 import argparse
 parser=argparse.ArgumentParser();parser.add_argument('--double',action='store_true');args=parser.parse_args()
 raw=json.load(gzip.open(P/'tsplib_raw.json.gz','rt'));out=[]
 for r in raw['rows']:
  c,d,o=load(r['case']);n=len(c);m=moves(n);i,j=m.T;rng=np.random.default_rng(90543+n);rows=[]
  for z in r['starts']:
   s=np.array(z['start']);best=cost(d,s);calls=0;tr=[];besttour=s.copy()
   while calls<256:
    p=besttour.copy()
    if args.double and calls<=253:
     a,b,c,e=sorted(rng.choice(n-1,4,replace=False)+1);p=np.r_[p[:a],p[c:e],p[b:c],p[a:b],p[e:]];calls+=3
    else:
     a=int(rng.integers(len(m)));p[i[a]+1:j[a]+1]=p[i[a]+1:j[a]+1][::-1];calls+=1
    costs=[cost(d,p)]
    while calls<256:
     q=np.roll(p,-1);a,b,c,e=p[i],q[i],p[j],q[j];delta=d[a,c]+d[b,e]-d[a,b]-d[c,e];k=int(delta.argmin());calls+=1
     if delta[k]>=0:break
     p[i[k]+1:j[k]+1]=p[i[k]+1:j[k]+1][::-1];costs.append(cost(d,p))
    v=cost(d,p)
    if v<=best:best=v;besttour=p.copy()
    tr.append(dict(costs=costs,best=best,calls=calls))
   assert sorted(besttour.tolist())==list(range(n));assert cost(d,besttour)==best
   rows.append(dict(draw=z['draw'],start=z['startcost'],best=best,calls=calls,candidate_slots=calls*len(m),besttour=besttour.tolist(),trajectory=tr,learned=z['policy']['train44']['best']))
  print(r['case'],'classical best',min(z['best'] for z in rows),'mean progress',np.mean([z['start']-z['best'] for z in rows]),'learned best',min(z['learned'] for z in rows),'mean progress',np.mean([z['start']-z['learned'] for z in rows]),'draw6',rows[6]['best'])
  out.append(dict(case=r['case'],rows=rows))
 with gzip.GzipFile(P/('tsp_equal_double.json.gz' if args.double else 'tsp_equal_cost.json.gz'),'wb',mtime=0) as f:f.write(json.dumps(out,separators=(',',':')).encode())
if __name__=='__main__':main()
