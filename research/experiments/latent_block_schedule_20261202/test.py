import numpy as np,torch,base,run,soft_base as sb
# independent oracle, exact initial repeated-block equality and grouped routing gradient.
torch.set_num_threads(1);torch.manual_seed(4);m=sb.Periodic(base.Model('static'));x,y=run.bank(8,4,'random',16,0);xx=torch.from_numpy(x)
s=np.broadcast_to(np.arange(4)[:,None],(4,len(x)));a=run.forward(m,xx,4,None,True);b=run.forward(m,xx,4,s,True);assert torch.equal(a,b)
s=np.random.default_rng(4).integers(4,size=(4,len(x)));z=run.forward(m,xx,4,s,True);z.sum().backward();assert all(v.grad is not None for b in m.blocks for v in b.parameters());assert torch.isfinite(z).all()
# compare grouped routing to one example at a time, and averaged copies at initialization.
with torch.no_grad():
 q=torch.cat([run.forward(m,xx[i:i+1],4,s[:,i],True) for i in range(len(x))]);assert torch.allclose(z,q,rtol=2e-5,atol=2e-5);assert torch.equal(a,run.forward(run.averaged(m),xx,4,None,True))
run.cfbank();print('PASS grouped routing, gradients, averaging, oracle; exact same fixed schedule')
