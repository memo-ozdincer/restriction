import json,itertools,collections
from pathlib import Path
ref=[int(x,16) for x in Path('published31.txt').read_text().splitlines()[1:]]
def verify(words):
 assert len(words)==len(set(words))
 assert all(w.bit_count()==6 and w.bit_length()<=31 for w in words)
 assert all((a^b).bit_count()>=8 for a,b in itertools.combinations(words,2))
verify(ref)
summ={}
for p in sorted(Path('.').glob('walk-*.txt')):
 words=set(ref);hist=collections.Counter()
 for i,line in enumerate(p.read_text().splitlines()):
  t,size,dist,_,_,insert,*removed=map(int,line.split())
  assert i==t and insert not in words and set(removed)=={w for w in words if (w^insert).bit_count()<8}
  words-=set(removed);words.add(insert)
  assert len(words)==size and len(words-set(ref))==dist
  hist[(size,dist)]+=1
 verify(words);summ[p.name]=dict(steps=i+1,max_distance=max(d for s,d in hist),max_distance_at_159=max(d for s,d in hist if s==159))
r=json.load(open('audit.json'))
comps=[json.loads(l) for l in open('components.jsonl')]
big=max(comps,key=lambda row:row['states']);edit=r['new_rows'][big['seed']]
i,j,a,b=[edit[k] for k in ['i','j','a','b']];old=ref[i],ref[j]
low=[w for w in ref if w not in old]+[a];higher=low+[b];verify(low);verify(higher)
assert len(low)==158 and len(higher)==159 and edit['novel_invariant']
comparisons=[[ (v&x).bit_count() for x in (a,b)] for v in old]
oa=[sum(1<<(5*x+((a*x*x+b*x+c)%5)) for x in range(5)) |1<<(25+a) for a,b,c in itertools.product(range(5),repeat=3)]
for p in ('greedy.txt','cyclic6.txt'):
 for line in Path(p).read_text().splitlines():
  vals=list(map(int,line.split()));verify(oa+vals[(3 if p=='greedy.txt' else 2):])
def pts(w):return [i for i in range(31) if w>>i&1]
Path('replay.json').write_text(json.dumps(dict(walks=summ,big=dict(seed=big['seed'],states=big['states'],removed=list(map(pts,old)),inserted=list(map(pts,[a,b])),cross_intersections=comparisons),components=len(comps),states=sum(x['states'] for x in comps)),indent=1)+'\n')
