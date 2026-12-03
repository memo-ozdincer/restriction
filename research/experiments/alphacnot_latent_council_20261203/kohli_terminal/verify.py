"""Independent arithmetic audit of compact output; does not claim full neural replay."""
import json,sys,math
from pathlib import Path
p=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).parent)
modes=['sampled','exact']
a={m:json.load(open(p/m/'history.json')) for m in modes}
s={m:json.load(open(p/m/'summary.json')) for m in modes}
assert len(a['sampled'])==len(a['exact'])==64
assert s['sampled']['initial_hash']==s['exact']['initial_hash']
stats={}
for mode,hist in a.items():
    mixed=0;credit=0;deltas=[];all_deltas=[];best=None
    for idx,h in enumerate(hist):
        assert h['i']==idx
        other=a['exact' if mode=='sampled' else 'sampled'][idx]
        for k in ['x','y','mask','T']:assert other[k]==h[k]
        cm=0
        for j,(yy,aa,rr,adv,pre,post) in enumerate(zip(h['y'],h['actions'],h['reward'],h['adv'],h['pre'],h['post'])):
            assert len(aa)==8 and len(pre)==len(post)==h['T']
            r=[int(k==yy) for k in aa];assert r==rr
            q=sum(r)/8;std=(q*(1-q))**.5
            g=[(v-q)/std if std>0 else 0 for v in r]
            assert max(abs(i-j) for i,j in zip(g,adv))<1e-5
            if std>0:
                mixed+=1;cm+=1;delta=post[-1]-pre[-1]
                all_deltas.append(delta)
                if pre[-1]>.05 and delta<0:
                    credit+=1;deltas.append(delta)
                    if best is None or delta<best['delta']:best={'i':idx,'j':j,'delta':delta,'T':h['T'],'pre':pre,'post':post,'reward':r,'adv':adv}
        assert h['mixed']==cm
    assert mixed==s[mode]['mixed']
    assert credit==s[mode]['credited_losses']
    if mode=='sampled' and best:
        w=s[mode]['witness'];assert w['i']==best['i'] and w['j']==best['j'];assert abs(w['drop']+best['delta'])<1e-6
    stats[mode]={'mixed':mixed,'credited_loss':credit,'all_mixed_mean_p_delta':sum(all_deltas)/max(1,len(all_deltas)),'largest_credit_loss':best}
ev={'initial':json.load(open(p/'sampled'/'eval_initial.json'))}
for m in modes:ev[m]=json.load(open(p/m/'eval_end.json'))
initial=ev['initial'];bands=[(2,11),(12,12),(13,19),(20,24),(25,40)]
panel={}
for lo,hi in bands:
    ids=[i for i,x in enumerate(initial) if lo<=x['hop']<=hi]
    ss={}
    base=[any(t==initial[i]['target'] for t in initial[i]['pred']) for i in ids]
    for m,rows in ev.items():
        assert all((r['index'],r['hop'],r['target'])==(b['index'],b['hop'],b['target']) for r,b in zip(rows,initial))
        correct=[any(t==rows[i]['target'] for t in rows[i]['pred']) for i in ids]
        ss[m]={'N':len(ids),'ever':sum(correct),'at8':sum(rows[i]['pred'][7]==rows[i]['target'] for i in ids),'at16':sum(rows[i]['pred'][15]==rows[i]['target'] for i in ids),'at32':sum(rows[i]['pred'][31]==rows[i]['target'] for i in ids),'lost_ever':sum(b and not c for b,c in zip(base,correct)),'gained_ever':sum(c and not b for b,c in zip(base,correct)),'q16':sum(rows[i]['p'][15] for i in ids)/len(ids)}
    panel[f'{lo}-{hi}']=ss
print(json.dumps({'training':stats,'heldout':panel},indent=2))
