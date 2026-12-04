from synthesize import *
import copy
def manifest(d):
    return {name:sha for sha,name in (l.strip().split(maxsplit=1) for l in (d/'results.sha256').read_text().splitlines())}
def main():
    files=sorted((HERE/'results').glob('*.json'));R0=[json.loads(f.read_text()) for f in files];assert len(R0)==75
    m={d:manifest(EX/d) for d in ('noise_capacity_comparison','noise_addition_selected')}
    for r in R0:
        p=Path(r['source']);name=str(Path(*p.parts[1:]))
        assert hashfile(EX/p)==r['source_sha']==m[p.parts[0]][name],r['source']
    n=0;negative=0
    for r in R0:
        if not r['proof']['proved']:continue
        w=json.loads((EX/r['source']).read_text())['weights'];z=proof(r['kind'],w,r['proposal'])
        assert json.loads(json.dumps(z))==r['proof'],r['source'];n+=1
        # Wrong readout columns must not be a valid NAND certificate.
        ww=copy.deepcopy(w);ww['out']=[list(reversed(x)) for x in ww['out']];ww['ob']=list(reversed(ww['ob']))
        wrong=proof(r['kind'],ww,r['proposal']);assert not wrong['proved'] and wrong['failed']=='readout';negative+=1
    for f in (HERE/'native_zero').glob('*.json'):
        r=json.loads(f.read_text())
        if not r['proof']['proved']:continue
        p=HERE/'results'/f.name;orig=json.loads(p.read_text());assert r['source_sha']==orig['source_sha']
        w=json.loads((EX/r['source']).read_text())['weights'];z=proof('nand',w,orig['proposal'],True);assert json.loads(json.dumps(z))==r['proof'];n+=1
        ww=copy.deepcopy(w);ww['out']=[list(reversed(x)) for x in ww['out']];ww['ob']=list(reversed(ww['ob']))
        wrong=proof('nand',ww,orig['proposal'],True);assert not wrong['proved'] and wrong['failed']=='readout';negative+=1
    larger=0
    for f in (HERE/'machine_radius').glob('*.json'):
        r=json.loads(f.read_text());p=EX/r['source'];assert hashfile(p)==r['source_sha'];w=json.loads(p.read_text())['weights']
        z=proof('nand',w,r['proposal'],True,perturbation='0.0001',global_radius='1.0002');assert z['proved'] and z['machine_corollary_possible']
        z['scope']=r['proof']['scope'];assert json.loads(json.dumps(z))==r['proof'];larger+=1
    print(json.dumps({'larger_radius_proofs_rechecked':larger,'source_hashes_verified':len(R0),'rational_successes_rechecked_from_saved_boxes':n,'reversed_readout_rejected':negative}))
if __name__=='__main__':main()
