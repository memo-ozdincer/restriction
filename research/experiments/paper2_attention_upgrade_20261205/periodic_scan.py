from diagnostics import *
motifs=['0','0011','0110','1100','1001','00001111','11110000']
if __name__=='__main__':
    L=512; b=np.array([list(map(int,(q*(L//len(q)+1))[:L])) for q in motifs],dtype=np.float32)
    o=np.stack([b,np.broadcast_to(np.arange(L)==0,b.shape)],-1)
    x=o@weights['enc.weight'].T+weights['enc.bias'];h=x.copy();y=np.cumsum(b,axis=1)%2
    for t in range(1,1025):
        h=batchstep(h,x,weights)
        if t in [64,128,256,512,1024]:
            z=(h@weights['out.weight'].T+weights['out.bias']).squeeze(-1)
            for j,p in enumerate(motifs):
                d=abs(h[j,len(p):]-h[j,:-len(p)]).max(-1)
                cut=np.where(d>1e-12)[0]
                print(t,p,'correct',int(((2*y[j]-1)*z[j]>0).sum()),'min margin',float((z[j]*(2*y[j]-1)).min()),'last nonperiodic',int(cut.max())+len(p) if len(cut) else -1,flush=True)
