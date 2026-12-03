from audit import *
def main():
    d=env.load('berlin52')[1]
    data=json.load(gzip.open(HERE/'raw.json.gz'))
    r=next(t for t in data['results'] if t['name']=='berlin52')['rows'][1]
    assert r['base']==8044
    inp=' '.join(map(str,[len(d),*d.flat,*r['root']]))
    rows=np.array([list(map(int,s.split())) for s in subprocess.run([sys.argv[1]],input=inp,text=True,capture_output=True,check=True).stdout.splitlines()])
    i=rows[:,0];cost=rows[:,1]
    stats=dict(total=len(rows),best_kick=int(i.min()),best_kick_after_descent=cost[i==i.min()].tolist(),best=int(cost.min()),
               improves=int((cost<8044).sum()),reaches=int((cost<=7891).sum()),descent_sweeps=int(rows[:,2].sum()))
    (HERE/'three_check.json').write_text(json.dumps(stats,indent=2)+'\n')
    print(stats)
if __name__=='__main__':main()
