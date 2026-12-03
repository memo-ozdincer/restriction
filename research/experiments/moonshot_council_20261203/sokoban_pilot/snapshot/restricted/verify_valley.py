import sys,json
from pathlib import Path
from collections import deque
ROOT=Path(__file__).parent;BASE=ROOT.parents[1];sys.path.insert(0,str(BASE))
from prepare import canonical,transform,dirs
from run import VEC,map_moves
src=canonical((BASE/'boards/641/frame1.xsb').read_text().splitlines());floor,bb,goals,player=src;bb=set(bb);prefix=(ROOT/'prefix.txt').read_text().strip()
# separately replay actual prefix and compare exact snapshot after translation
for ch in prefix:
 dx,dy=VEC[ch.lower()];nextp=player[0]+dx,player[1]+dy;assert nextp in floor
 if nextp in bb:
  q=nextp[0]+dx,nextp[1]+dy;assert q in floor and q not in bb and ch.isupper();bb.remove(nextp);bb.add(q)
 else:assert ch.islower()
 player=nextp
target=canonical((ROOT/'snapshot.xsb').read_text().splitlines())
dx=min(x for x,y in target[0])-min(x for x,y in floor);dy=min(y for x,y in target[0])-min(y for x,y in floor)
def trans(z):return z[0]+dx,z[1]+dy
assert tuple({trans(z) for z in a} for a in (floor,bb,goals))==target[:3] and trans(player)==target[3]
f,b,g,p=target
def component(p,b):
 seen={p};q=[p]
 for x,y in q:
  for dx,dy in dirs:
   a=x+dx,y+dy
   if a in f and a not in b and a not in seen:seen.add(a);q.append(a)
 return seen
def search(k):
 start=(frozenset(b),min(component(p,b)));states={start};q=[start]
 for boxes,pl in q:
  assert boxes!=g
  allowed=component(pl,boxes)
  for x,y in boxes:
   for dx,dy in dirs:
    a=x-dx,y-dy;dest=x+dx,y+dy
    if a not in allowed or dest not in f or dest in boxes:continue
    nb=(boxes-{(x,y)})|{dest}
    if len(nb-g)>k:continue
    ss=(nb,min(component((x,y),nb)))
    if ss not in states:states.add(ss);q.append(ss)
 return len(states)
r={k:search(k) for k in (2,3)};assert r=={2:530,3:35858}
print(json.dumps(dict(exact_prefix_replay=True,source_snapshot_equal=True,placed=len(b&g),independent_exhausted_state_counts=r,requires_at_least_four_offgoal=True),indent=2))
