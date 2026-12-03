"""Test whether changing one pair of row images changes a native latent answer as predicted."""
import hashlib
import json
import sys

import numpy as np
import operand_audit as source

SELECTED=(("native","42-rl",149,14),("native","44-ce",134,0),("transfer","44-ce",29,13))
REPEATS=512


def run(bank,model,i,operand):
    n,h,long=(8,3,False) if bank=="native" else (16,7,True)
    x=source.layer.gen(source.SEED+n,n,source.N,long)[0][i:i+1]
    f=source.SOURCE/"trajectory/results/pointer"/(model+".pt")
    w=source.layer.load_pt(f)["t600"]
    assert source.layer.digest(w)==json.loads(f.with_suffix(".json").read_text())['hashes']['t600']
    q=source.layer.linear(w,x[:,:1],"enc")
    rows=source.layer.linear(w,x[:,1:],"enc")
    for _ in range(h):
        q=source.step(w,q,rows)
    logits=source.layer.linear(w,source.layer.norm(w,q[:,0],"final"),"out")[0]
    dec=int(logits.argmax())
    actual=int(source.layer.oracle(x,h)[0,-1])
    keys=x[0,1:,:16].argmax(1)
    u,v=[int(np.flatnonzero(keys==key)[0]) for key in [dec,operand]]
    rng=np.random.default_rng(819276+i)
    tables=np.repeat(x[:,1:],REPEATS,axis=0)
    vals=np.asarray([rng.permutation(keys) for _ in range(REPEATS)])
    twins=vals.copy()
    twins[:,[u,v]]=vals[:,[v,u]]
    vals_all=np.concatenate((vals,twins))
    tables=np.tile(tables,(2,1,1))
    tables[:,:,16:32]=np.eye(16)[vals_all]
    rows=source.layer.linear(w,tables,"enc")
    encoded=source.encode_key(w,np.asarray([dec]))
    out={}
    for mode,state in [('native',q),('decoded',encoded),('decoded_norm',encoded*np.linalg.norm(q)/np.linalg.norm(encoded))]:
        pred=source.decode(w,source.step(w,np.repeat(state,len(tables),axis=0),rows))
        outcome={}
        for name,pos in [('behavioral',v),('displayed',u)]:
            is_one=pred==vals_all[:,pos]
            outcome[name+'_both']=int((is_one[:REPEATS]&is_one[REPEATS:]).sum())
            outcome[name+'_individual']=int(is_one.sum())
        outcome['pred']=pred.tolist()
        out[mode]=outcome
    return dict(bank=bank,model=model,row=i,truth=actual,decoder=dec,operand=operand,
                logits=logits.tolist(),logits_order=np.argsort(-logits).tolist(),modes=out,
                table_salt=819276+i,bank_hash=hashlib.sha256(tables.tobytes()).hexdigest())


if __name__=="__main__":
    (source.HERE/'twins.json').write_text(json.dumps([run(*x) for x in SELECTED],separators=(',',':'))+'\n')
