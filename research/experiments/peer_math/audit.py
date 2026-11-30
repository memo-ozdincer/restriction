"""Independently replay certificates and validate all pairing/accounting invariants."""
import argparse,json,hashlib,collections
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
import env

def main():
 a=argparse.ArgumentParser();a.add_argument('--results',type=Path,required=True);args=a.parse_args();P=args.results;out=[]
 for k in ('linear4','perm3'):
  st,T,D,F=env.graph(k);m=json.loads((P/f'{k}-metadata.json').read_text());assert m['transition_sha256']==hashlib.sha256(T.tobytes()).hexdigest()
  bank=m['tasks'];train={q['root'] for q in bank if q['split']=='train'};test={q['root'] for q in bank if q['split']=='test'};assert not train&test
  assert not {env.canon(k,st[r]) for r in train}&{env.canon(k,st[r]) for r in test}
  source=json.loads((P/f'{k}-source.json').read_text());cert=0
  for s in source:
   for row in s['rows']:
    assert row['root'] in train and len(row['prefix'])==row['depth']
    assert env.replay(k,st[row['root']],row['prefix'])==st[row['state']]
    assert env.replay(k,st[row['root']],row['prefix']+row['suffix'])==st[0]
    assert len(row['prefix'])+len(row['suffix'])<=m['horizon']
    cert+=1
  res=[];ex=0;wins=0;max_diff=0.
  for s in source:
   rows={}
   for mode in ('ordinary','own','peer','own-switch','peer-switch'):
    r=json.loads((P/f"{k}-seed{s['seed']}-{mode}.json").read_text());assert r['fork']==s['fork'];rows[mode]=r
    assert r['total']['padded_slots']+(0 if mode=='ordinary' else r['collection_padded'])==(900+48)*256*24
    z=np.load(P/f"{k}-seed{s['seed']}-{mode}-exact.npz")
    for stage,array,suffix in [('evaluation',z['v'],''),('switch_evaluation',z['swv'],'-switch')]:
     stage_suffix='-switch-switch' if suffix=='-switch' and mode in ('own','peer') else suffix
     with np.load(P/f"{k}-seed{s['seed']}-{mode}{stage_suffix}.npz") as w:
      h=np.tanh(F.astype(np.float64)@w['w0'].astype(np.float64)+w['w1']);p=h@w['w2'].astype(np.float64)+w['w3'];p-=p.max(1,keepdims=True);p=np.exp(p);p/=p.sum(1,keepdims=True)
     M=csr_matrix((p.ravel(),(np.repeat(np.arange(len(st)),12),T.ravel())),shape=(len(st),len(st)));v=(D==0).astype(float)
     for i in range(m['horizon']):v=M@v;v[0]=1
     diff=float(abs(v-array).max());max_diff=max(max_diff,diff);assert diff<2e-5,(k,s['seed'],mode,stage,diff)
     assert np.all(array>=0) and np.all(array<=1+1e-11) and array[0]==1
     for q in r[stage]:
      assert q['words']==list(st[q['root']]) and abs(q['exact']-array[q['root']])<1e-12
      for n,yes in [('winning',True),('failed',False)]:
       if n in q:
        assert (env.replay(k,st[q['root']],q[n])==st[0])==yes
        ex+=1;wins+=yes
    q=[q for q in r['evaluation'] if q['split']=='test']
    sw=[q for q in r['switch_evaluation'] if q['split']=='test']
    summary=dict(kind=k,seed=r['seed'],mode=mode,sample_hard=sum(x['wins'] for x in q if x['label']=='hard'),sample_mod=sum(x['wins'] for x in q if x['label']=='moderate'),mean_hard=float(np.mean([x['exact'] for x in q if x['label']=='hard'])),mean_mod=float(np.mean([x['exact'] for x in q if x['label']=='moderate'])),switch_hard=float(np.mean([x['exact'] for x in sw if x['label']=='hard'])),switch_mod=float(np.mean([x['exact'] for x in sw if x['label']=='moderate'])),full_depth=r['full_depth'],active=r['total']['active_calls'],restore=r['total'].get('restored_episodes',0),matched_unique=dict(own=sum(d['own_unique'] for t in r['support'] for d in t['strata']),peer=sum(d['peer_unique'] for t in r['support'] for d in t['strata']),shared=sum(d['shared_unique'] for t in r['support'] for d in t['strata'])))
    res.append(summary)
   for mode in ('own','peer'):
    assert rows[mode]['switch_digest']==rows[mode+'-switch']['switch_digest']
    assert rows[mode]['first_total']==rows[mode+'-switch']['first_total']
   for x,y in [('own','peer'),('own-switch','peer-switch')]:
    def hist(mode):
     c=collections.Counter()
     for r in rows[mode]['uses']:c[(r['root'],r['depth'])]+=r['n'];assert r['source']==s['seed'] if mode.startswith('own') else r['source']!=s['seed']
     return c
    assert hist(x)==hist(y)
    assert rows[x]['total'].get('restored_prefix_moves',0)==rows[y]['total'].get('restored_prefix_moves',0)
  print(k,'source certs',cert,'evaluation certificates',ex,'winning',wins,'cross-host float64 recurrence max abs diff',max_diff)
  out+=res
 (P/'audit_summary.json').write_text(json.dumps(out,indent=2))
 for k in ('linear4','perm3'):
  print(k)
  for mode in ('ordinary','own','peer','own-switch','peer-switch'):
   r=[q for q in out if q['kind']==k and q['mode']==mode]
   print(mode, 'hard',sum(q['sample_hard'] for q in r),'mod',sum(q['sample_mod'] for q in r),'exact hard',round(np.mean([q['mean_hard'] for q in r])*100,3),'switch hard',round(np.mean([q['switch_hard'] for q in r])*100,3),'seed hard',[round(q['mean_hard']*100,2) for q in r], 'restore',[q['restore'] for q in r])
if __name__=='__main__':main()
