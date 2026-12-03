import sys,random,json,gzip
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'sort28_window'))
from probe import counterexample

def data(n,net,tag):
    pool=[]
    redundant=[]
    for t,l in enumerate(net):
        for j in range(len(l)):
            mod=net[:t]+[l[:j]+l[j+1:]]+net[t+1:]
            x=counterexample(n,mod)
            if x is None: redundant.append([t,j])
            else: pool.append(x)
    rand=random.Random(20261204)
    pool+= [sum(1<<i for i in rand.sample(range(n),1+s%(n-1))) for s in range(512)]
    pool=list(dict.fromkeys(pool))
    (here/f'{tag}.in').write_text(f'{n} {len(net)}\n'+'\n'.join(str(len(l))+' '+' '.join(f'{a} {b}' for a,b in l) for l in net)+'\n'+str(len(pool))+'\n'+' '.join(map(str,pool))+'\n')
    return redundant

if __name__=='__main__':
    for n in (28,27,26,25):
        if n==28:net=json.loads((here.parent/'sort28_window/network.json').read_text())
        else:
            d=json.load(gzip.open(here/f'reduction{n}.json.gz','rt'))
            net=min(d['refined'],key=lambda r:r['final'])['net']
        print(n,data(n,net,str(n)),flush=True)
