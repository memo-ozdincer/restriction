"""Independent data/metric/budget audit of published checkpoint continuations (no Torch needed)."""
import argparse,hashlib,json,re
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
P=Path(__file__).parent
p=argparse.ArgumentParser();p.add_argument('--artifacts',default='/tmp/ut-pub-artifacts-20261202');a=p.parse_args()
A=Path(a.artifacts);R=P/'results';meta=json.loads((P/'artifacts_manifest.json').read_text())
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
def toks(s):return re.findall(r'<[^>]+>',s)
train=json.loads((A/'train.json').read_text());test=json.loads((A/'test_small.json').read_text());vocab=['<pad>']+json.loads((A/'vocab.json').read_text())
ids={k:i for i,k in enumerate(vocab)}
atomic={}
for r in train:
    k=toks(r['input_text'])
    if len(k)==2:atomic[tuple(k)]=toks(r['target_text'])[-2]
assert len(atomic)==2000
def label(r):
    k=toks(r['input_text']);v=k[0]
    for rr in k[1:]:v=atomic[v,rr]
    assert v==toks(r['target_text'])[-2]
    return ids[v]
x_train=np.zeros((3200,50),dtype=np.int64);y_train=[]
for i,j in enumerate(meta['indices']):
    r=train[j];k=[ids[z] for z in toks(r['input_text'])];assert len(k)<=13
    x_train[i,:len(k)]=k;y_train.append(label(r))
y_train=np.array(y_train,dtype=np.int64)
seen=Counter();y=[];hops=[]
for r in test:
    h=len(toks(r['input_text']))-1
    if 2<=h<=40 and r['type']==f'{h}hop_test':
        seen[h]+=1
        if seen[h] <= (50 if h==12 else 20):hops.append(h);y.append(label(r))
y=np.array(y);hops=np.array(hops);assert len(y)==810
for line in (P/'results.sha256').read_text().splitlines():
    h,f=line.split()
    if f.endswith('.json'):assert sha(P/f)==h
smoke=json.loads((R/'smoke.json').read_text());assert smoke['qualifies']
models={mode:json.loads((R/f'{mode}.json').read_text()) for mode in ('frozen','fixed','noise10','noise30')}
steps=smoke['steps'];loops=meta['loops'][:steps];h=hashlib.sha256()
for i in range(steps):h.update(x_train[i*32:(i+1)*32].tobytes()+y_train[i*32:(i+1)*32].tobytes())
expected=h.hexdigest()
source=smoke['cfg']['source_state_hash']
regions={'native_2_11':(2,11),'native_12':(12,12),'ood_13_19':(13,19),'ood_20_24':(20,24),'ood_25_40':(25,40),'ood_all13_40':(13,40)}
rows={}
for mode,d in models.items():
    assert d['cfg']['source_state_hash']==source
    if mode!='frozen':
        c=d['training'];assert c['steps']==steps and c['loop_plan']==loops and c['examples']==steps*32
        assert c['token_ticks']==sum(loops)*32*50
        assert c['attention_pair_ticks']==sum(loops)*32*50*50*4
        assert c['transformer_layer_token_ticks']==sum(loops)*32*50*4
        assert c['bank_sha256']==expected,(mode,c['bank_sha256'],expected)
        assert c['perturbation']['draws']==sum(loops)*32*50*768 and c['perturbation']['loops']==sum(loops)
    e=d['eval'];p=np.array(e['predictions']);assert p.shape==(810,32) and np.array_equal(y,e['target']) and np.array_equal(hops,e['hops'])
    good=p==y[:,None];aps={k:np.array(v) for k,v in e['adaptive_predictions'].items()}
    assert set(aps)=={f'{lab}-{T}' for lab in ('paper','code') for T in (16,32)}
    for k,ar in aps.items():
        T=int(k.split('-')[-1]);assert ((ar[:,1]>=2)&(ar[:,1]<=T)).all()
        assert np.array_equal(ar[:,0],p[np.arange(len(y)),ar[:,1]-1])
    for hop,z in e['per_hop'].items():
        ii=hops==int(hop);g=good[ii];first=np.where(g.any(1),g.argmax(1)+1,0)
        pers=np.logical_and.accumulate(g[:,::-1],1)[:,::-1]
        assert z['n']==int(ii.sum()) and z['correct_counts']==g.sum(0).tolist()
        assert z['first_hit_hist']==np.bincount(first,minlength=33).tolist()
        assert z['persistent_counts']==pers.sum(0).tolist()
        assert z['ever_correct']==int(g.any(1).sum()) and z['retain_16_to32']==int(g[:,15:].all(1).sum()) and z['correct_16']==int(g[:,15].sum())
        for k,ar in aps.items():
            z2=z['halting'][k];assert z2['correct']==int((ar[ii,0]==y[ii]).sum());assert abs(z2['mean_steps']-ar[ii,1].mean())<1e-9
            assert z2['step_hist']==np.bincount(ar[ii,1],minlength=33).tolist()
    rows[mode]=dict(regions={},cfg=d['cfg'],weight_provenance=d['weights'],training=d['training'],seconds=d['seconds'])
    for name,(l,u) in regions.items():
        ii=(hops>=l)&(hops<=u);g=good[ii]
        a2={k:dict(correct=int((ar[ii,0]==y[ii]).sum()),mean_steps=float(ar[ii,1].mean())) for k,ar in aps.items()}
        reg=dict(n=int(ii.sum()),counts={str(t):int(g[:,t-1].sum()) for t in (8,12,16,24,32)},all_loops=g.sum(0).tolist(),
                 ever=int(g.any(1).sum()),retain16=int(g[:,15:].all(1).sum()),correct16=int(g[:,15].sum()),adaptive=a2)
        rows[mode]['regions'][name]=reg
pairs={}
for mode in ('noise10','noise30'):
    a=np.array(models[mode]['eval']['predictions'])==y[:,None]
    for baseline in ('frozen','fixed'):
        b=np.array(models[baseline]['eval']['predictions'])==y[:,None]
        for name,(l,u) in regions.items():
            ii=(hops>=l)&(hops<=u)
            pairs[f'{mode}-vs-{baseline}-{name}']={str(T):dict(noise_only=int((a[ii,T-1]&~b[ii,T-1]).sum()),baseline_only=int((b[ii,T-1]&~a[ii,T-1]).sum())) for T in (8,16,24,32)}
(P/'audit.json').write_text(json.dumps(dict(rows=rows,pairs=pairs,smoke=smoke,bank_sha256=expected,steps=steps,matched_per_item_counts='verified, no independent full weight replay'),indent=2)+'\n')
print('Verified selected official labels, bank and all recorded counts; steps',steps,'loop sum',sum(loops))
for mode,row in rows.items():
    print(mode, {k:(v['n'],v['counts'],v['adaptive']['paper-32']['correct']) for k,v in row['regions'].items()})
