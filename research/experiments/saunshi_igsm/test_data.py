from data import *

def test_oracle():
    x=np.array([row(Q,ABS,ref(8)),row(SUB,8,literal(1),ref(9)),row(CONST,3,literal(4)),row(ADD,9,ref(3),literal(3)),row(CONST,1,literal(2))])
    assert solve(x)==(4,2,{8,9,3})
    assert solve(x[[0,4,3,2,1]])==solve(x)

def test_generation():
    rng=np.random.default_rng(42)
    for d,n in ((0,4),(1,8),(3,8),(8,12),(6,24)):
        x,y=bank(rng,32,d,n)
        assert x.shape==(32,n+1,6)
        for a,b in zip(x,y):assert solve(a)[:2]==(b,d)
        for k in ('leaf','query'):
            a,b,c,e=pairbank(rng,64,d,n,k)
            assert np.all(b!=e) and np.all(np.count_nonzero(a!=c,axis=(1,2))==1)
            assert all(solve(xx)[0]==yy for xx,yy in zip(c,e))
    assert len(set(bank(rng,200,3,8)[1]))==P
if __name__=='__main__':test_oracle();test_generation();print('independent symbolic interpreter, depth and one-field counterfactual tests pass')
