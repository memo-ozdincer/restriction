import json,sys,glob,numpy as np
rows=[q for f in glob.glob(sys.argv[1]+'/frozen-*.json') for q in json.load(open(f))['rows'] if q['mode']=='null']
sc={frac:(np.mean([q['kl_protected'] for q in rows if q['frac']==frac]),np.mean([q['kl_unprotected'] for q in rows if q['frac']==frac])) for frac in sorted({q['frac'] for q in rows})}
a=[f for f,(k,u) in sc.items() if k<=.03 and u>=.01];b=[f for f,(k,u) in sc.items() if k<=.03]
chosen=max(a or b or [min(sc)])
open(sys.argv[1]+'/scale.json','w').write(json.dumps({'train_only_scale_diagnostic':{str(k):list(v) for k,v in sc.items()},'chosen':chosen},indent=2))
print(chosen)
