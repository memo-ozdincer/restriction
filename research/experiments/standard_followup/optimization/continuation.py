from audit import *
def edges(p):
    return {tuple(sorted((i,j))) for i,j in zip(p,np.roll(p,-1))}
def main():
    a=argparse.ArgumentParser()
    a.add_argument('binary')
    args=a.parse_args()
    data=json.load(gzip.open(HERE/'raw.json.gz'))
    weights=np.array(json.loads((HERE.parents[1]/'exposure_cpu_launch/results/common-results/tsp-root-44.json').read_text())['weights'],'f')
    result=[]
    for task in data['results']:
        name=task['name']
        env.P=HERE if (HERE/f'{name}.tsp').exists() else ARCHIVE
        coords,d,_=env.load(name)
        n=len(d)
        m=env.moves(n)
        for s in task['rows']:
            root=np.array(s['root'])
            base=s['base']
            choice=int(np.argmax(s['learned_p']))
            i,j=m[choice]
            f=env.TSP.features(coords,d,m,root[None,:])[0]
            pgeo=prob(10*f[:,12]+f[:,13]+f[:,14])
            first_geom_mass=float(pgeo@np.array([r[-1]<base for r in s['records']]))
            parent=root.copy()
            parent[i+1:j+1]=parent[i+1:j+1][::-1]
            text=subprocess.run([args.binary],input=' '.join(map(str,[n,*d.flat,*parent])),text=True,capture_output=True,check=True).stdout
            records=[list(map(int,l.split())) for l in text.splitlines()]
            assert records[choice][-1]==base
            value=np.array([r[-1] for r in records])
            win=value<base
            f=env.TSP.features(coords,d,m,parent[None,:])[0]
            def excluded(q):
                q=q.copy()
                q[choice]=0.
                return q/q.sum()
            p=prob(f@weights)
            gain=prob(10*f[:,12])
            legal=np.ones(len(gain),bool)
            legal[choice]=False
            bestgain=np.zeros(len(m))
            bestgain[np.flatnonzero(legal)[np.argmax(f[legal,12])]]=1
            arms=dict(native=p,gain=gain,native_ex=excluded(p),gain_ex=excluded(gain),greedy_ex=bestgain,
                      uniform_ex=excluded(np.ones(len(m))),geometry_ex=excluded(prob(10*f[:,12]+f[:,13]+f[:,14])))
            second=int(np.argmax(p))
            v,w=m[second]
            seq=parent.copy()
            seq[v+1:w+1]=seq[v+1:w+1][::-1]
            final,steps=env.repair(d,seq,m)
            assert env.cost(d,final)==value[second]
            result.append(dict(name=name,draw=s['draw'],base=base,first=choice,first_geom_mass=first_geom_mass,
                               first_record=s['records'][choice],second=second,second_record=records[second],
                               lost_edges=len(edges(root)-edges(seq)),first_inverse_mass=[p[choice],gain[choice]],
                               second_stats={k:dict(mass=float(v@win),gain=float(v@np.maximum(0,base-value))) for k,v in arms.items()},
                               records=records,native_probs=p.tolist()))
    with gzip.GzipFile(HERE/'continued.json.gz','wb',mtime=0) as out:
        out.write(json.dumps(result,separators=(',',':')).encode())
    for name in dict.fromkeys(s['name'] for s in result):
        rows=[s for s in result if s['name']==name]
        print(name,round(np.mean([s['first_geom_mass'] for s in rows]),3),[(k,round(np.mean([s['second_stats'][k]['mass'] for s in rows]),3)) for k in rows[0]['second_stats']])
if __name__=='__main__':
    main()
