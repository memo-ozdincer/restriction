from hamming import *
def main():
    base=json.load(gzip.open(HERE/'hamming.json.gz'))
    weights={s:{k:np.array(v,'f') for k,v in json.loads((MODEL/f'{s}-fixed.json').read_text())['weights'].items()} for s in range(42,46)}
    rows=[]
    for tag in base['instances']:
        name=tag['name']; width,limit=map(int,name.removeprefix('hamming').split('-'))
        A,sha=decode(HERE/'dimacs'/f'{name}.clq.b',width,limit)
        assert sha==tag['sha256']
        rng=np.random.default_rng(29177+width*100+limit)
        for j in range(4):
            x=rng.standard_normal(1<<width,dtype='f')
            for seed,w in weights.items():
                source=next(r for r in tag['rows'] if r['arm']==seed and r['draw']==j)
                seq=rollout(A,x,w,seed,normalize=True)
                assert all((i^v).bit_count()>=limit for t,i in enumerate(seq) for v in seq[:t])
                assert all(any((i^v).bit_count()<limit for v in seq) for i in range(1<<width))
                rows.append(dict(name=name,seed=seed,draw=j,original=source['length'],scaled=len(seq),path=seq))
        print(name,[(s,[r['scaled'] for r in rows if r['name']==name and r['seed']==s]) for s in weights],flush=True)
    with gzip.GzipFile(HERE/'scaled_codes.json.gz','wb',mtime=0) as f:f.write(json.dumps(rows,separators=(',',':')).encode())
if __name__=='__main__':main()
