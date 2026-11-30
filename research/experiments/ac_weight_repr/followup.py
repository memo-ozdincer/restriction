from audit import *
def main():
    d=json.loads((HERE/'results.json').read_text()); 
    out=[]
    for seed in (42,43,44,45):
        a,b=[load(seed,k) for k in ('ordinary','branch')]
        p,q=probs(a),probs(b)
        for name,z in [('prob_mean',(p+q)*.5),('logit_mean',np.sqrt(p*q))]:
            z/=z.sum(1,keepdims=True)
            out.append(dict(seed=seed,arm=name,**exact_p(z,True)))
        print(seed,[(x['arm'],x['root_success'],x['root_entry'],x['root_conditional']) for x in out if x['seed']==seed],flush=True)
    chosen=[]
    for seed in (42,43,44,45):
        eligible=[r for r in d['rows'] if r['seed']==seed and r['arm'] in ('ordinary','branch','donor_trunk','donor_head','interp0.5')]
        key=lambda r: .25*r['groups']['train_barrier']+.25*r['groups']['train_control']+.5*r['groups']['train_moderate']
        c=max(eligible,key=key);chosen.append(dict(seed=seed,arm=c['arm'],train_score=key(c),test=c['groups']))
    (HERE/'followup.json').write_text(json.dumps(dict(rows=out,chosen=chosen),indent=2))
if __name__=='__main__':main()
