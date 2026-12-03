from pretrained import *
class Node:
 def __init__(self,prior):self.prior=prior;self.count=0;self.value=0.;self.children={}
 def q(self):return self.value/self.count if self.count else 0.
def expand(net,n,b):
 pr=net.policy([b])[0];n.children={c:Node(float(pr[c])) for c in legal(b[1])};return net.val[b]
def mcts(net,b,N):
 r=Node(1);expand(net,r,b);calls=1
 for i in range(N):
  s=b;node=r;path=[node];w=False
  while node.children and not w and s[1]!=FULL:
   c=max(node.children,key=lambda c:-node.children[c].q()+2*node.children[c].prior*math.sqrt(node.count)/(1+node.children[c].count));node=node.children[c];path.append(node);s,w=play(*s,c)
  if w:v=-1.
  elif s[1]==FULL:v=0.
  else:v=expand(net,node,s);calls+=1
  for n in reversed(path):n.count+=1;n.value+=v;v=-v
 c=max(r.children,key=lambda c:r.children[c].count);return c,calls,{c+1:n.count for c,n in r.children.items()}
def main():
 t=time.time();data=json.load(open(P/'pretrained_results.json'));results=[]
 for name,rows in data['rows'].items():
  select=[r for r in rows if r['native']<.05 and (name=='large' or r.get('two',0)>.9)];net=ONNX(SOURCE/'web/models'/f'{name}.onnx',[])
  for r in select:
   b=parse(r['sequence']);z=dict(model=name,sequence=r['sequence'],native=r['native'],one=r['one'],two=r['two'],depth4=r['depth4'],mcts={})
   for N in (16,64,256):
    c,n,vc=mcts(net,b,N);z['mcts'][str(N)]=dict(column=c+1,optimal=c in opts(*b),calls=n,visits=vc)
   results.append(z);print(name,r['sequence'],r['native'],r['two'],z['depth4'],[a['optimal'] for a in z['mcts'].values()],flush=True)
 (P/'mcts_check.json').write_text(json.dumps(dict(wall_seconds=time.time()-t,rows=results),indent=2))
if __name__=='__main__':main()
