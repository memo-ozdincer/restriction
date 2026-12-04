from synthesize import *
import synthesize as base
import adder_context as ctx
def do(f):
    r=json.loads(f.read_text());ctx.K=r['K'];p=EX/r['source'];assert hashfile(p)==r['source_sha']
    w={k:np.asarray(v,dtype='d') for k,v in json.loads(p.read_text())['weights'].items()};base.grammar=ctx.grammar_ctx
    vals,obs,opts,out,N=ctx.grammar_ctx('addition',w);H=len(w['bias']);offset={k:x@w['obs']+w['bias'] for k,x in obs.items()}
    reach={k:np.zeros((2,H)) for k in vals}
    def step(k,cs):
        z=lin(reach[k],w['self'])+offset[k]
        if cs:z+=lin(sum(reach[c] for c in cs),N)
        return np.tanh(z)+np.array([[-EPS],[EPS]])
    for t in range(100):
        im={k:np.stack([step(k,cs) for cs in opts[k]]) for k in vals};im={k:np.array([v[:,0].min(0),v[:,1].max(0)]) for k,v in im.items()}
        if all(np.all(v[0]>=reach[k][0]) and np.all(v[1]<=reach[k][1]) for k,v in im.items()):break
        for k,v in im.items():reach[k]=np.clip(np.array([np.minimum(reach[k][0],v[0]-1e-6),np.maximum(reach[k][1],v[1]+1e-6)]),-R,R)
    else:
        return dict(source=r['source'],source_sha=r['source_sha'],candidate=f.name,reach={k:v.tolist() for k,v in reach.items()},proof=dict(proved=False,failed='reach_closure'))
    result=proof('addition',w,r['proposal'],True,reach)
    return dict(source=r['source'],source_sha=r['source_sha'],candidate=f.name,reach={k:v.tolist() for k,v in reach.items()},sweeps=t+1,proof=result)
if __name__=='__main__':
    dst=HERE/'adder_reach';dst.mkdir(exist_ok=True)
    files=[f for f in sorted((HERE/'adder_context').glob('*.json')) if json.loads(f.read_text())['diagnostics']['stage']=='entry']
    assert len(files)==3
    for f in files:
        z=do(f);(dst/f.name).write_text(json.dumps(z,indent=2)+'\n');print(f.name,z['proof']['proved'],z['proof'].get('failed'),z['proof'].get('class_'),flush=True)
