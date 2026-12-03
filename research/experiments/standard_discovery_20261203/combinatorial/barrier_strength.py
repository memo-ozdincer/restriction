from gset_audit import *
def main():
 A,e=read(55);s=np.array(next(z['before'] for z in json.load(gzip.open(P/'gset_escape.json.gz','rt')) if z['pairgain']<=0 and z['next_higher_tick'] is not None));n=len(s);g,p=gains(s,A,e);nbr=[set(A.indices[A.indptr[i]:A.indptr[i+1]].tolist()) for i in range(n)];sets={tuple(sorted((int(a),int(b)))) for a,b in e};target=score(s,e);out=[]
 assert g.max()<=0 and p.max()<=0
 for size in (3,4):
  sets={tuple(sorted((*q,j))) for q in sets for j in set.union(*(nbr[i] for i in q))-set(q)}
  def gain(q):
   return int(sum(g[i] for i in q)-2*sum(s[i]*s[j] for k,i in enumerate(q) for j in q[k+1:] if j in nbr[i]))
  gs=[gain(q) for q in sets];m=max(gs);q=min(q for q,v in zip(sets,gs) if v==m);z=s.copy();z[list(q)]*=-1;assert score(z,e)-target==m
  row=dict(size=size,n=len(sets),positive=sum(v>0 for v in gs),max_gain=m,witness=q);print(row);out.append(row)
  if m>0:break
 (P/'barrier_strength.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
