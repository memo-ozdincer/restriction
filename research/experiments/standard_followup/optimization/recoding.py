from audit import *
def ids(p,m):
    n=len(p)
    edge=np.minimum(p,np.roll(p,-1))*n+np.maximum(p,np.roll(p,-1))
    a,b=edge[m.T]
    return np.minimum(a,b)*n*n+np.maximum(a,b)
def scan(tour,coords,d,m,weights,records,target,base):
    orig=ids(tour,m)
    indices=np.argsort(orig)
    refs=orig[indices]
    pay=np.array([r[-1]<base for r in records])
    output=[]
    for rev,sequence in enumerate((tour,tour[::-1])):
        for j in range(len(tour)):
            p=np.roll(sequence,j)
            identity=ids(p,m)
            loc=np.searchsorted(refs,identity)
            assert np.all(refs[loc]==identity)
            physical=indices[loc]
            f=env.TSP.features(coords,d,m,p[None,:])[0]
            q=prob(f@weights)
            inverse_q=q[np.argmax(physical==target)]
            output.append([rev,j,float(inverse_q),float(q@pay[physical])])
    return output
def classical_3opt(p,d):
    n=len(p)
    best=env.cost(d,p)
    witness=None
    checked=0
    for a in range(n):
        for b in range(a+2,n):
            for c in range(b+2,n):
                if a==0 and c==n-1: continue
                aa,bb,cc=p[a],p[b],p[c]
                A,B,C=p[(a+1)%n],p[(b+1)%n],p[(c+1)%n]
                original=d[aa,A]+d[bb,B]+d[cc,C]
                # Remove 3 disjoint edges and join three remaining paths into a cycle.
                # Fix wraparound path C...aa. Permute/reverse other two.
                paths=[(A,bb),(B,cc)]
                for order in (paths,paths[::-1]):
                    for u,v in [order[0],order[0][::-1]]:
                        for w,x in [order[1],order[1][::-1]]:
                            added={(min(aa,u),max(aa,u)),(min(v,w),max(v,w)),(min(x,C),max(x,C))}
                            removed={(min(aa,A),max(aa,A)),(min(bb,B),max(bb,B)),(min(cc,C),max(cc,C))}
                            if removed&added: continue
                            val=env.cost(d,p)+d[aa,u]+d[v,w]+d[x,C]-original
                            checked+=1
                            if val<best:
                                best=val
                                witness=dict(removed=sorted(removed),added=sorted(added))
    return dict(cost=int(best),evaluations=checked,witness=witness)
def main():
    data=json.load(gzip.open(HERE/'raw.json.gz'))
    cont=json.load(gzip.open(HERE/'continued.json.gz'))
    weights=np.array(json.loads((HERE.parents[1]/'exposure_cpu_launch/results/common-results/tsp-root-44.json').read_text())['weights'],'f')
    out=[]
    for task in data['results']:
        name=task['name']
        env.P=HERE if (HERE/f'{name}.tsp').exists() else ARCHIVE
        coords,d,_=env.load(name)
        m=env.moves(len(d))
        for row in task['rows']:
            look=next(s for s in cont if s['name']==name and s['draw']==row['draw'])
            root=np.array(row['root'])
            k=look['first']
            first=scan(root,coords,d,m,weights,row['records'],k,row['base'])
            i,j=m[k]
            next_state=root.copy()
            next_state[i+1:j+1]=next_state[i+1:j+1][::-1]
            second=scan(next_state,coords,d,m,weights,look['records'],k,row['base'])
            assert np.isclose(first[0][3],row['metrics']['native']['mass'])
            assert np.isclose(second[0][3],look['second_stats']['native']['mass'])
            r=dict(name=name,draw=row['draw'],first=first,second=second)
            if name=='berlin52' and row['draw']==1:
                r['three_opt']=classical_3opt(root,d)
            out.append(r)
    with gzip.GzipFile(HERE/'recoding.json.gz','wb',mtime=0) as f:
        f.write(json.dumps(out,separators=(',',':'),default=int).encode())
    for r in out:
        if r['name']=='berlin52' or r['name']=='kroA100':
            for key in ['first','second']:
                arr=np.asarray(r[key])[:,3]
                print(r['name'],r['draw'],key,np.round([arr.min(),np.median(arr),arr.max()],3))
            if 'three_opt' in r: print(r['three_opt'])
if __name__=='__main__':
    main()
