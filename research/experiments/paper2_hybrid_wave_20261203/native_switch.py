from interfaces import *
def run(a,b):
 path=src/'noise30-2.json';raw=json.load(open(path));w={k:dyadic(np.array(v)) for k,v in raw['weights'].items()};target=cv(json.load(open(prev/f'wave-2-{b}-0.json'))['W'])
 def off(tag):return tuple(sum(Q(v)*w['obs'][j][i] for j,v in enumerate(tag))+w['bias'][i] for i in range(16))
 offsets=[off([0,0,1,0])]+[off([int(v[0]),int(v[1]),0,0]) for v in [a]*25+[b]]
 def F(x,y,o):
  z=mul(x,w['self']);z=z if y is None else add(z,mul(y,w['near']))
  return tuple(tuple(tanh_bound(v,bool(i)) for v in row) for i,row in enumerate(shift(z,o)))
 h=[((Q(0),)*16,)*2]*27
 for t in range(24):
  # Restrict exact calculation to dependency cone of cell26 at tick24.
  # Updating all positions is simpler and numerically sound.
  h=[F(x,None if i==0 else h[i-1],o) for i,(x,o) in enumerate(zip(h,offsets))]
 z=h[-1];witness=[]
 for i in range(16):
  if z[1][i]<target[0][i]:witness.append({'coord':i,'side':'lower','gap':str(target[0][i]-z[1][i]),'gap_float':float(target[0][i]-z[1][i])})
  if z[0][i]>target[1][i]:witness.append({'coord':i,'side':'upper','gap':str(z[0][i]-target[1][i]),'gap_float':float(z[0][i]-target[1][i])})
 return {'source':a,'target':b,'source_sha':hashfile(path),'length':26,'prefix_length':25,'tick':24,'disturbance':0,'out_of_target_exact':bool(witness),'witness':witness,'actual_box':serialize(z),'target_box':serialize(target)}
if __name__=='__main__':
 r=[run(a,b) for a,b in [('01','10'),('10','01')]]
 (P/'native-switch.json').write_text(json.dumps(r,indent=2))
 for x in r:print(x['source'],x['target'],x['out_of_target_exact'],x['witness'])
