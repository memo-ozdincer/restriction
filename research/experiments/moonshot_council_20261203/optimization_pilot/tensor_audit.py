from pathlib import Path
from fractions import Fraction as F
from itertools import combinations,product
from collections import defaultdict,Counter
import zipfile,io,json,hashlib
P=Path(__file__).resolve().parent;archive=Path('/tmp/moonshot-rigidity.zip');assert hashlib.sha256(archive.read_bytes()).hexdigest()=='e3663c16a2fd2b17bd9df9eab295e63330b75c90ea8fab9bca4584bbac915e88'
z=zipfile.ZipFile(archive);w=zipfile.ZipFile(io.BytesIO(z.read(next(x for x in z.namelist() if x.endswith('jsc_public_proof_dependency.zip')))));p=zipfile.ZipFile(io.BytesIO(w.read(next(x for x in w.namelist() if x.endswith('submission_review_20260908.zip')))))
oldpath=next(x for x in p.namelist() if x.endswith('rank12/rigidity12_certificate/family_t2.json'));altpath=next(x for x in p.namelist() if x.endswith('strong12_obstruction/alternative_raw16.json'));oldraw=json.loads(p.read(oldpath));alt=json.loads(p.read(altpath))
def decode(raw):return [tuple(tuple(F(a,b) for a,b in v) for v in t) for t in raw]
def tensor(terms):
 d=defaultdict(F)
 for t in terms:
  for (i,a),(j,b),(k,c) in product(*[[(i,v) for i,v in enumerate(f) if v] for f in t]):d[i,j,k]+=a*b*c
 return {k:v for k,v in d.items() if v}
def expected(n,output_t):
 return {(i*n+k,k*n+j,(j*n+i if output_t else i*n+j)):F(1) for i,j,k in product(range(n),repeat=3)}
def canon(v):
 a=next(x for x in v if x);return tuple(x/a for x in v)
def census(terms):
 shared=[];merges=[]
 for i,j in combinations(range(len(terms)),2):
  eq=[m for m in range(3) if canon(terms[i][m])==canon(terms[j][m])]
  if eq:shared.append(dict(i=i+1,j=j+1,modes=eq))
  if len(eq)>=2:merges.append(dict(i=i+1,j=j+1,modes=eq))
 return dict(n=len(terms),pair_flip_candidates=len(shared),merge_candidates=len(merges),shared=shared,merges=merges)
old=decode(oldraw);new=decode(alt['alternative_factors']);rem=set(alt['support_1indexed']);assert len(old)==48 and len(new)==len(rem)==12
combo=[t for i,t in enumerate(old,1) if i not in rem]+new
T=tensor(old);orientation=[x for x in (False,True) if T==expected(4,x)];assert len(orientation)==1, list(T.items())[:8]
assert tensor([old[i-1] for i in rem])==tensor(new) and tensor(combo)==T
# Standard 2x2 Strassen matrix multiplication direct recursive composition.
r=lambda a:tuple(F(x) for x in a)
S=[(r([1,0,0,1]),r([1,0,0,1]),r([1,0,0,1])),(r([0,0,1,1]),r([1,0,0,0]),r([0,0,1,-1])),(r([1,0,0,0]),r([0,1,0,-1]),r([0,1,0,1])),(r([0,0,0,1]),r([-1,0,1,0]),r([1,0,1,0])),(r([1,1,0,0]),r([0,0,0,1]),r([-1,1,0,0])),(r([-1,0,1,0]),r([1,1,0,0]),r([0,0,0,1])),(r([0,1,0,-1]),r([0,0,1,1]),r([1,0,0,0]))]
assert tensor(S)==expected(2,False)
def kron(a,b):return tuple(a[(i//2)*2+j//2]*b[(i%2)*2+j%2] for i,j in product(range(4),repeat=2))
SS=[tuple(kron(a,b) for a,b in zip(t,u)) for t,u in product(S,S)];assert tensor(SS)==expected(4,False)
if orientation[0]:SS=[(a,b,tuple(c[j*4+i] for i,j in product(range(4),repeat=2))) for a,b,c in SS]
assert tensor(SS)==T
res=dict(archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),source_files=[oldpath,altpath],source_hashes={x:hashlib.sha256(p.read(x)).hexdigest() for x in [oldpath,altpath]},tensor_nonzero=len(T),output_transposed=orientation[0],replacement_support=sorted(rem),replacement_tensor_nonzero=len(tensor(new)),old=census(old),post_replacement=census(combo),strassen2=census(S),strassen4=census(SS))
(P/'tensor_audit.json').write_text(json.dumps(res,indent=2))
# compact exact factors for independent replay, no source code imported
(P/'D2_factors.json').write_bytes(p.read(oldpath));(P/'D2_replacement.json').write_bytes(p.read(altpath))
print({k:{x:v[x] for x in ['n','pair_flip_candidates','merge_candidates']} for k,v in res.items() if isinstance(v,dict) and 'n' in v}, 'replacement support',sorted(rem),'transpose?',orientation[0])
