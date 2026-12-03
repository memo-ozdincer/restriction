from tensor_audit import F,tensor,expected,census,canon,Path,json,hashlib,Counter
import tarfile,math
P=Path(__file__).resolve().parent;arc=Path('/tmp/moonshot-cloudroom/schemes/4x4x4_rank48_seeds.tar.xz')
def flip(terms,i,j,m):
 t=list(terms);u=list(t[i]);v=list(t[j]);a=next(x for x in u[m] if x);b=next(x for x in v[m] if x);x,y=[k for k in range(3) if k!=m]
 assert canon(u[m])==canon(v[m]);u[m]=canon(u[m]);v[m]=u[m];u[x]=tuple(a*z for z in u[x]);v[x]=tuple(b*z for z in v[x]);u[x],v[y]=tuple(a+b for a,b in zip(u[x],v[x])),tuple(a-b for a,b in zip(v[y],u[y]));assert all(any(z!=0 for z in q) for q in u+v);t[i],t[j]=tuple(u),tuple(v);assert tensor(terms)==tensor(t);return t
res=[];witness=[];orient=Counter()
with tarfile.open(arc) as f:
 man=json.load(f.extractfile('4x4x4_rank48_seeds/manifest.json'));assert len(man['seeds'])==636
 for r in man['seeds']:
  if r['field']!='Q':continue
  data=json.load(f.extractfile('4x4x4_rank48_seeds/'+r['file']));assert data['n']==[4,4,4] and data['m']==48
  terms=[tuple(tuple(F(x) for x in v) for v in t) for t in zip(data['u'],data['v'],data['w'])];T=tensor(terms);ori=[t for t in (False,True) if T==expected(4,t)];assert len(ori)==1,(r['file'],len(T));orient[str(ori[0])]+=1
  c=census(terms);rec={**r,'pair_flips':c['pair_flip_candidates'],'merges':c['merge_candidates']}
  if c['shared']:
   rec['shared']=c['shared'];hit=c['shared'][0];i,j=hit['i']-1,hit['j']-1;m=hit['modes'][0]
   if len(hit['modes'])==1:
    new=flip(terms,i,j,m);witness.append(dict(file=r['file'],pair=hit,old=[[[str(v) for v in vec] for vec in terms[k]] for k in (i,j)],new=[[[str(v) for v in vec] for vec in new[k]] for k in (i,j)]))
  res.append(rec)
assert len(res)==552
s=dict(n=len(res),verified_orientations=dict(orient),flippable=sum(r['pair_flips']>0 for r in res),mergeable=sum(r['merges']>0 for r in res),per_family={fam:dict(n=sum(r['family']==fam for r in res),flippable=sum(r['family']==fam and r['pair_flips']>0 for r in res)) for fam in set(r['family'] for r in res)},archive_sha256=hashlib.sha256(arc.read_bytes()).hexdigest())
(P/'tensor_seed_audit.json').write_text(json.dumps(dict(summary=s,rows=res,witness=witness),indent=2));print(s,'witnesses',len(witness))
