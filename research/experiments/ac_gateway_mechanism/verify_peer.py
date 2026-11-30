"""Standalone native source-bank and result checks."""
import json, pathlib, collections
import baseline as b
from run import setup
P=pathlib.Path(__file__).parent
R=P/'peer_results'
h=setup()
assert h==json.load(open(P/'results/metadata.json'))['graph_sha256']
train={t['root'] for t in b.BANK if t['split']=='train'}
src=json.load(open(R/'source_bank.json'));verified=0
for s in src:
    for r in s['rows']:
        assert r['root'] in train and r['seed']==s['seed']
        assert 1<=r['depth']<64 and len(r['prefix'])==r['depth']
        assert len(r['prefix'])+len(r['suffix'])<=64
        assert b.replay(b.ST[r['root']],r['prefix'],11)==b.ST[r['state']]
        x=b.replay(b.ST[r['state']],r['suffix'],11)
        assert b.length(x)==2 and x[0].lower()!=x[1].lower()
        verified+=1
print('bank rows independently replayed',verified)
ev=0;win=0
for s in range(42,46):
    common=json.load(open(P/f'results/seed{s}.json'))
    old=json.load(open(P/f'../ac_barriers/results/seed{s}.json'))
    assert common['fork']==old['fork']
    assert common['arms']['ordinary']['final_digest']==old['arms']['ordinary']['final_digest']
    assert common['arms']['ordinary']['evaluation']==old['arms']['ordinary']['evaluation']
    arms={}
    for mode in ('ordinary-extra','own-matched','peer-matched','peer-available'):
        d=json.load(open(R/f'seed{s}-{mode}.json'))
        arms[mode]=d
        assert d['fork']==common['fork']
        for r in d['evaluation']:
            for field in ('win_example','fail_example'):
                if field not in r:continue
                a=r[field]; x=b.replay(b.ST[r['root']],a,11)
                assert (b.length(x)==2)==(field=='win_example')
                ev+=1;win+=field=='win_example'
    own,peer=arms['own-matched'],arms['peer-matched']
    assert own['support']==peer['support']
    assert own['totals']['branch_episodes']==peer['totals']['branch_episodes']
    assert own['totals']['restored_prefix_moves']==peer['totals']['restored_prefix_moves']
    def depth(d):
        c=collections.Counter()
        for u in d['uses']:c[u['depth']]+=u['n']
        return c
    assert depth(own)==depth(peer)
    assert {u['source'] for u in own['uses']}=={s}
    assert all(u['source']!=s for u in peer['uses'])
    print(s,'matched total snapshots',sum(x['matched_count'] for x in own['support']),'roots',sum(x['matched_count']>0 for x in own['support']),'of',len(own['support']),'peer-only roots',sum(x['matched_count']==0 and x['peer_count']>0 for x in own['support']),'restored episodes',own['totals']['branch_episodes'],'mean depth',own['totals']['restored_prefix_moves']/own['totals']['branch_episodes'])
print('stored evaluation examples replayed',ev,'wins',win)
