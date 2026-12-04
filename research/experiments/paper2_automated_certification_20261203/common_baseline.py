from synthesize import *
if __name__=='__main__':
    p=EX/'noise_addition_selected/checkpoint.npz';meta=json.loads((p.parent/'checkpoint.json').read_text());assert hashfile(p)==meta['checkpoint_sha256']
    with np.load(p) as r:
        w={k:r[f'w_{k}'].copy() for k in meta['keys']}
        m={k:r[f'm_{k}'].copy() for k in meta['keys']}
        v={k:r[f'v_{k}'].copy() for k in meta['keys']}
    assert hashlib.sha256(b''.join(a.tobytes() for d in (w,m,v) for a in d.values())).hexdigest()==meta['source_fork_hash']
    ww={k:x.astype('d') for k,x in w.items()};B,d=synth('addition',ww)
    z=proof('addition',ww,B) if d['stage']=='proposal_ready' else dict(proved=False,failed='synthesis_'+d['stage'])
    r=dict(source=str(p.relative_to(EX)),sha=meta['checkpoint_sha256'],scope='common pre-continuation fork, secondary diagnostic not a final arm',diagnostics=d,proposal={k:b.tolist() for k,b in B.items()},proof=z)
    (HERE/'common_baseline.json').write_text(json.dumps(r,indent=2)+'\n');print(d,z['proved'])
