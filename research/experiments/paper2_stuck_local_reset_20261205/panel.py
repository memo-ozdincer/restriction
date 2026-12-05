from run import *
def eval_batch(X,Y,H,T,mode,j):
    hs=H.clone(); out=[]; changed=torch.zeros(len(X),dtype=torch.bool);trigger=torch.zeros(len(X),dtype=torch.bool)
    proj=n.projection(X)
    if mode=='always':
        hs[:,:,j-3:j+4]=proj[:,:,j-3:j+4]
    for t in range(T+1):
        e=(n.head(hs).argmax(1)!=Y)
        changed|=(~e[:,j:]).any(1)
        if mode=='trigger' and t==16:
            trigger=~changed
            hs[trigger,:,j-3:j+4]=proj[trigger,:,j-3:j+4]
            e=(n.head(hs).argmax(1)!=Y)
        out.append(e.numpy().copy())
        if t<T:hs=recur(X,hs)
    return np.stack(out,1),trigger.numpy()
if __name__=='__main__':
    records=[];raw={};t0=time.perf_counter()
    with torch.inference_mode():
        for W in (128,512):
            X=torch.tensor(d[f'w{W}_input_bits']*2.-1.,dtype=torch.float32)[:,None];Y=target(X);H=n.projection(X)
            for _ in range(W):H=recur(X,H)
            assert ((n.head(H).argmax(1)==Y).all())
            for j in (W//8,W//2,W*7//8):
                Xp=X.clone();Xp[:,:,j]*=-1;Yp=target(Xp)
                for mode in ('raw','always','trigger'):
                    e,trigger=eval_batch(Xp,Yp,H,W,mode,j)
                    if mode=='raw':
                        old=d[f'w{W}_j{j}_a{W}_carry_errors']; print('cross-host mismatch count',W,j,int((e!=old).sum()),'final mismatch',int((e[:,-1]!=old[:,-1]).sum()),flush=True); assert np.array_equal(e[:,-1],old[:,-1])
                    raw[f'w{W}_j{j}_{mode}']=e;raw[f'w{W}_j{j}_{mode}_trigger']=trigger
                    rr=dict(width=W,j=j,mode=mode,n=len(e),trigger=int(trigger.sum()),solved=int((~e[:,-1].any(1)).sum()),persistent=[persistent(z) for z in e],prefix_errors=int(e[:,:,:j].sum()))
                    records.append(rr);print(rr,flush=True)
    np.savez_compressed(P/'panel_raw.npz',**raw);(P/'panel.json').write_text(json.dumps(dict(rows=records,wall=time.perf_counter()-t0),indent=2))
