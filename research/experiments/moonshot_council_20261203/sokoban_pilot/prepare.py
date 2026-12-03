import json,hashlib,sys,re,csv
from pathlib import Path
from html.parser import HTMLParser
from collections import deque
class P(HTMLParser):
 def __init__(self):super().__init__();self.rows=[];self.row=None;self.cell=None
 def handle_starttag(self,t,a):
  if t=='tr':self.row=[]
  if t in ('td','th') and self.row is not None:self.cell=[]
 def handle_data(self,d):
  if self.cell is not None:self.cell.append(d)
 def handle_endtag(self,t):
  if t in ('td','th') and self.cell is not None:self.row.append(''.join(self.cell).strip());self.cell=None
  if t=='tr' and self.row is not None:self.rows.append(self.row);self.row=None
def read_xsb(path):
 out=[];rows=[]
 for l in path.read_text().splitlines():
  if '#' in l and all(c in '# -_@+$*.' for c in l):rows.append(l)
  elif rows and l.strip() and all(c in ' -_' for c in l):rows.append(l)
  elif rows:
   while rows and '#' not in rows[-1]:rows.pop()
   out.append(rows);rows=[]
 if rows:out.append(rows)
 return out
dirs=[(0,-1),(1,0),(0,1),(-1,0)]
def canonical(rows):
 floor={(x,y) for y,r in enumerate(rows) for x,c in enumerate(r) if c!='#'}
 pl=[(x,y) for y,r in enumerate(rows) for x,c in enumerate(r) if c in '@+'];assert len(pl)==1
 b={(x,y) for y,r in enumerate(rows) for x,c in enumerate(r) if c in '$*'};g={(x,y) for y,r in enumerate(rows) for x,c in enumerate(r) if c in '.+*'}
 inside=set(pl);q=list(pl)
 for x,y in q:
  for dx,dy in dirs:
   c=x+dx,y+dy
   if c in floor and c not in inside:inside.add(c);q.append(c)
 assert not ((b^g)-inside),'nontrivial inaccessible goals/boxes'
 return inside,b&inside,g&inside,pl[0]
def transform(p,frame):
 x,y=p
 if frame>=4:x=-x
 for _ in range(frame%4):x,y=-y,x
 return x,y
def render(board,frame):
 f,b,g,p=board
 f,b,g,p={transform(x,frame) for x in f},{transform(x,frame) for x in b},{transform(x,frame) for x in g},transform(p,frame)
 x0=min(x for x,y in f)-1;x1=max(x for x,y in f)+1;y0=min(y for x,y in f)-1;y1=max(y for x,y in f)+1
 def c(z):
  if z not in f:return '#'
  if z==p:return '+' if z in g else '@'
  if z in b:return '*' if z in g else '$'
  return '.' if z in g else ' '
 return '\n'.join(''.join(c((x,y)) for x in range(x0,x1+1)) for y in range(y0,y1+1))+'\n'
def main():
 source=Path(sys.argv[1]);html=Path(sys.argv[2]);out=Path(__file__).parent
 p=P();p.feed(html.read_text());rows=[r for r in p.rows if len(r)==18 and r[0].isdigit()];none=[r for r in rows if r[11]=='✓'];assert len(none)==261
 rank1=sorted(none,key=lambda r:(int(r[14]),int(r[15]),int(r[0])))
 rank2=sorted(none,key=lambda r:(int(r[15]),int(r[14]),int(r[0])))
 ctrl=sorted([r for r in rows if not r[3] and any(r[4:9]) and r[11]!='✓'],key=lambda r:(int(r[14]),int(r[15]),int(r[0])))
 got=[];seen=set();levels=source/'levels/Open Test Suite';(out/'boards').mkdir(exist_ok=True)
 for rank,n,group in [(rank1,8,'few_floors'),(rank2,8,'few_boxes'),(ctrl,4,'prior_solved_control')]:
  count=0
  for r in rank:
   file=levels/(r[1]+'.xsb')
   if not file.exists():continue
   raw=read_xsb(file)[int(r[2])-1]
   try:board=canonical(raw)
   except AssertionError:continue
   # verify dimensions/reachable floors/box counts against source table
   if len(board[0])!=int(r[14]) or len(board[1])!=int(r[15]):continue
   frames=[render(board,j) for j in range(8)];key=min(frames)
   if key in seen:continue
   seen.add(key);count+=1;id=r[0];d=out/'boards'/id;d.mkdir(exist_ok=True)
   (d/'original.xsb').write_text('\n'.join(raw)+'\n')
   for j,f in enumerate(frames):(d/f'frame{j}.xsb').write_text(f)
   got.append(dict(id=id,group=group,row=r,source_file=str(file.relative_to(source)),source_sha=hashlib.sha256(file.read_bytes()).hexdigest(),canonical_sha=hashlib.sha256(key.encode()).hexdigest()))
   if count==n:break
  assert count==n,(group,count)
 (out/'panel.json').write_text(json.dumps(dict(html_sha=hashlib.sha256(html.read_bytes()).hexdigest(),source_revision='8664be2fd3c16f2334b25fd86a42aaf3fe57b850',rows=got),indent=2))
if __name__=='__main__':main()
