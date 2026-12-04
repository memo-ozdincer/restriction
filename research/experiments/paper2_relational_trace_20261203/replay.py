"""Recheck serialized exact certificates, independently of synthesis."""
import gzip,json,glob,copy,os
import blocks,periodic,reset_run,suffix_reset
def read(p):
    if not os.path.isfile(p):p += '.gz'
    with (gzip.open(p,'rt') if p.endswith('.gz') else open(p)) as f:return json.load(f)
if __name__=='__main__':
    paths=sorted(glob.glob('blocks-?-1-?.json*')+glob.glob('reset-proof-*.json*')+glob.glob('periodic-*.json*')+glob.glob('suffix-proof-*.json*'))
    count=0
    for p in paths:
        r=read(p)
        if not r.get('proof',{}).get('proved'):continue
        if p.startswith('blocks'):q=blocks.verify(r)
        elif p.startswith('reset'):q=reset_run.verify(r)
        elif p.startswith('suffix'):q=suffix_reset.verify(r)
        else:q=periodic.verify(r['stream'],tuple(map(tuple,r['pattern'])),r['carry'],r)
        assert q==r['proof'] or q['proved'],(p,q)
        count+=1;print(p,q,flush=True)
    r=read(sorted(glob.glob('blocks-1-1-0.json*'))[0])
    r['ends'][0]=[[0]*16,[0]*16]
    assert not blocks.verify(r)['proved']
    print('negative control rejected; exact certificates:',count)
