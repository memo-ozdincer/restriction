from synthesize import *
import synthesize as base
if __name__=='__main__':
    base.EPS=1e-4;base.R=1.0002
    dst=HERE/'machine_radius';dst.mkdir(exist_ok=True)
    for f in sorted((HERE/'native_zero').glob('*.json')):
        r=json.loads(f.read_text());p0=r['proof']
        if not p0['proved'] or p0['machine_corollary_possible']:continue
        p=EX/r['source'];assert hashfile(p)==r['source_sha'];w={k:np.asarray(v,dtype='d') for k,v in json.loads(p.read_text())['weights'].items()}
        B,d=synth('nand',w)
        z=proof('nand',w,B,native_zero=True,perturbation='0.0001',global_radius='1.0002') if d['stage'] in ('proposal_ready','entry') else dict(proved=False,failed='synthesis_'+d['stage'])
        if z['proved']:z['scope']='exact real tanh plus 1e-4 per-coordinate error; native-zero leaf, full arbitrary internal state; machine direct argmax conditional on scalar rounding and tanh budget'
        rr=dict(source=r['source'],source_sha=r['source_sha'],epsilon=1e-4,global_radius=1.0002,proposal={k:b.tolist() for k,b in B.items()},diagnostics=d,proof=z)
        (dst/f.name).write_text(json.dumps(rr,indent=2)+'\n');print(f.name,d,z['proved'],z.get('remaining_tanh_budget'),flush=True)
