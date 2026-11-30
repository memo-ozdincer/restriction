"""Reproduce native six-tick panels and check every paired training record."""
import collections,importlib.util,json
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
for name in ('noise_composition_discovery','noise_composition_extensions','noise_graph_algorithms'):
    root=ROOT.parent/name;spec=importlib.util.spec_from_file_location(name,root/'run.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    res=[];pairs=collections.defaultdict(list)
    for f in sorted((root/'results').glob('*.json')):
        r=json.load(open(f));pairs[r['domain'],r['seed']].append(r)
        if name!='noise_graph_algorithms':
            w={k:np.array(v,'f') for k,v in r['weights'].items()};ch=mod.tree(depth=3);x,y=mod.tasks(r['domain'],np.random.default_rng(90603),128,ch,balance=True);p,_=mod.forward(w,x,ch,6)
            res.append(dict(domain=r['domain'],seed=r['seed'],mode=r['mode'],exact=float(p[np.arange(len(y)),y].mean()),greedy=int((p.argmax(1)==y).sum()),n=len(y)))
    assert len(pairs)=={'noise_composition_discovery':21,'noise_composition_extensions':15,'noise_graph_algorithms':9}[name]
    for k,ds in pairs.items():
        assert len(ds)==2 and ds[0]['fork']==ds[1]['fork']
        for c in ('forward_node_ticks','backward_node_ticks','attempts'):assert ds[0]['counts'][c]==ds[1]['counts'][c]
        for e in ds[0]['eval']:
            assert ds[0]['eval'][e]['node_ticks']==ds[1]['eval'][e]['node_ticks']
            assert ds[0]['eval'][e]['labels']==ds[1]['eval'][e]['labels']
    if res:(root/'native6.json').write_text(json.dumps(res,indent=2)+'\n')
    print(name,len(pairs),'paired fork, proposal, node-tick, and label-count audits passed')
