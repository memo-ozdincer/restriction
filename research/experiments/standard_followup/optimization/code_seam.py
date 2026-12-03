from hamming import *
def main():
    data=json.load(gzip.open(HERE/'hamming.json.gz'))['instances']
    entry=next(t for t in data if t['name']=='hamming8-4')
    rng=np.random.default_rng(29177+8*100+4);x=rng.standard_normal(256,dtype='f')
    out=[]
    for seed in (42,45):
        path=next(r['path'] for r in entry['rows'] if r['arm']==seed and r['draw']==0)
        for k in range(1,5):
            pref=path[:k]
            possible=[i for i in range(256) if all((i^j).bit_count()>=4 for j in pref)]
            q=possible.copy();p=pref.copy()
            while q:
                d=[sum(0<(i^j).bit_count()<4 for j in q) for i in q];low=min(d)
                i=max((v for v,t in zip(q,d) if t==low),key=lambda v:x[v])
                p.append(i);q=[j for j in q if (i^j).bit_count()>=4]
            # Exact branch and bound, counts every compatible subset with standard cardinality pruning.
            best=p.copy();calls=0
            def explore(q,choices):
                nonlocal calls,best
                calls+=1
                while q:
                    if len(choices)+len(q)<=len(best):return
                    i=q[-1];q=q[:-1]
                    arr=choices+[i]
                    if len(arr)>len(best):best=arr
                    explore([j for j in q if (i^j).bit_count()>=4],arr)
            complete=len(possible)<=50
            if complete:explore(possible,pref)
            out.append(dict(seed=seed,k=k,prefix=pref,legal=len(possible),repaired=p,lower_bound=len(best),witness=best,
                            exact=complete,search_calls=calls))
    row=next(r for r in out if r['seed']==42 and r['k']==3)
    prefix=row['prefix']
    candidates=[i for i in range(256) if all((i^j).bit_count()>=4 for j in prefix)]
    from functools import lru_cache
    @lru_cache(None)
    def longest(c):
        if not c:return 0
        i=c[0]
        return max(longest(c[1:]),1+longest(tuple(j for j in c[1:] if (i^j).bit_count()>=4)))
    row['next_choices']={i:dict(legal=len(rest),max_final=4+longest(rest)) for i in candidates
                         for rest in [tuple(j for j in candidates if (i^j).bit_count()>=4)]}
    from collections import Counter
    print(Counter(r['max_final'] for r in row['next_choices'].values()))
    print([(r['seed'],r['k'],r['legal'],len(r['repaired']),r['lower_bound'],r['exact']) for r in out])
    (HERE/'code_seam.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
