"""Figure XII values transcribed with PDF layout; isolated 12 lies column9."""
import json
P={0:[1],1:[20],2:[260],3:[2570,690],4:[18990,20540,3640],5:[97320,176505,37880,1320],6:[360325,917960,322750,11580],7:[813870,2448985,925340,15840],8:[798120,2072000,365540],9:[216378,350120,13340],10:[5040,1920],11:[480],12:[24]}
h={(k,k+j):v for k,vs in P.items() for j,v in enumerate(vs)};h[4,9]=12
o={}
for f in ['census.jsonl','census_single.jsonl']:
 r=json.loads(open(f).readlines()[-1]);g={(b,d):v for d,k,b,v in r['joint_hist'] if k==2}
 delta={str(k):g.get(k,0)-h.get(k,0) for k in sorted(set(g)|set(h)) if g.get(k,0)!=h.get(k,0)}
 assert r['distance_hist']==[sum(v for (b,d),v in h.items() if d==i) for i in range(16)]
 o[f]=delta
open('published_comparison.json','w').write(json.dumps({'published_states':sum(h.values()),'published_tight':sum(v for (b,d),v in h.items() if b==d),'exact_distance_histogram_both_match':True,'differences':o},indent=2)+'\n')
