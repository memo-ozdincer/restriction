"""Vectorized graph cells and manually differentiated recurrent updates."""
import numpy as np
import trainer as tr

WIDTH={'tanh':16,'sign':16,'gru':9,'lstm':7,'stateless':16}

def init(kind,d,rng):
    H=WIDTH[kind]
    if kind in ('tanh','sign','stateless'):
        w=tr.init(d,rng,H)
        if kind=='stateless':w['b2']=np.zeros(H,'f')
        return w
    C,K,_=tr.DOMAINS[d]
    gates=3 if kind=='gru' else 4
    w={'self':rng.normal(0,.3/np.sqrt(H),(H,gates*H)).astype('f'),
       'left':rng.normal(0,.3/np.sqrt(H),(H,gates*H)).astype('f'),
       'obs':rng.normal(0,.4,(C+K,gates*H)).astype('f'),
       'bias':np.zeros(gates*H,'f'),
       'out':rng.normal(0,.3/np.sqrt(H),(H,C)).astype('f'),
       'ob':np.zeros(C,'f')}
    # Conventional positive forget bias for LSTM; no task-specific prior.
    if kind=='lstm': w['bias'][H:2*H]=1.
    return w

def sigmoid(x):
    return 1/(1+np.exp(-np.clip(x,-40,40)))

def forward(kind,w,x,ch,T,noise=None,cache=False,allnodes=False):
    B,N,_=x.shape;H=w['out'].shape[0];idx=np.flatnonzero(ch[:,0]>=0);a,b=ch[idx].T
    h=np.zeros((B,N,H),'f');cell=np.zeros_like(h);bx=x@w['obs']+w['bias'];hist=[]
    for t in range(T):
        prev=h;prev_cell=cell;nb=np.zeros_like(h);nb[:,idx]=h[:,a]+h[:,b]
        if kind in ('tanh','sign'):
            z=np.tanh(prev@w['self']+nb@w['left']+bx)
            new=z if kind=='tanh' else np.where(z>=0,1.,-1.).astype('f')
            saved=(z,)
        elif kind=='stateless':
            z=np.tanh(nb@w['left']+bx);new=np.tanh(z@w['self']+w['b2']);saved=(z,new)
        elif kind=='gru':
            # Update/reset gates, then reset-before candidate (Cho-style).
            base=nb@w['left']+bx
            z,r=np.split(sigmoid(prev@w['self'][:,:2*H]+base[:,:,:2*H]),2,-1)
            q=np.tanh((prev*r)@w['self'][:,2*H:]+base[:,:,2*H:])
            new=(1-z)*prev+z*q;saved=(z,r,q)
        else:
            raw=prev@w['self']+nb@w['left']+bx
            i,f,o,g=np.split(raw,4,-1)
            i,f,o=sigmoid(i),sigmoid(f),sigmoid(o);g=np.tanh(g)
            cell=f*prev_cell+i*g
            tc=np.tanh(cell);new=o*tc;saved=(i,f,o,g,tc)
        if cache:hist.append((prev,nb,prev_cell,saved))
        h=new if noise is None else new+noise[t]
    last=h if allnodes else h[:,0]
    logits=last@w['out']+w['ob'];p=np.exp(logits-logits.max(-1,keepdims=True));p/=p.sum(-1,keepdims=True)
    return p,(hist,x,h[:,0],idx,a,b)

def grad(kind,w,ca,dl):
    hist,x,last,idx,a,b=ca;H=w['out'].shape[0];g={k:np.zeros_like(v) for k,v in w.items()}
    g['out']=last.T@dl;g['ob']=dl.sum(0);dh=np.zeros((*x.shape[:2],H),'f');dh[:,0]=dl@w['out'].T;dc=np.zeros_like(dh)
    for prev,nb,prev_cell,saved in reversed(hist):
        if kind in ('tanh','sign'):
            # Identity STE through sign(tanh), then exact tanh derivative.
            (z,)=saved;raw=dh*(1-z*z);pr=raw@w['self'].T
            g['self']+=prev.reshape(-1,H).T@raw.reshape(-1,H)
        elif kind=='stateless':
            z,new=saved;top=dh*(1-new*new);g['self']+=z.reshape(-1,H).T@top.reshape(-1,H);g['b2']+=top.reshape(-1,H).sum(0)
            raw=(top@w['self'].T)*(1-z*z);pr=np.zeros_like(prev)
        elif kind=='gru':
            z,r,q=saved;dq=dh*z*(1-q*q);dz=dh*(q-prev)*z*(1-z)
            qr=dq@w['self'][:,2*H:].T;dr=qr*prev*r*(1-r)
            raw=np.concatenate((dz,dr,dq),-1);pr=dh*(1-z)+qr*r+raw[:,:,:2*H]@w['self'][:,:2*H].T
            g['self'][:,:2*H]+=prev.reshape(-1,H).T@raw[:,:,:2*H].reshape(-1,2*H)
            g['self'][:,2*H:]+=(prev*r).reshape(-1,H).T@dq.reshape(-1,H)
        else:
            i,f,o,c,tc=saved;dc=dc+dh*o*(1-tc*tc)
            raw=np.concatenate((dc*c*i*(1-i),dc*prev_cell*f*(1-f),dh*tc*o*(1-o),dc*i*(1-c*c)),-1)
            dc=dc*f;pr=raw@w['self'].T
            g['self']+=prev.reshape(-1,H).T@raw.reshape(-1,4*H)
        flat=raw.reshape(-1,raw.shape[-1])
        g['left']+=nb.reshape(-1,H).T@flat
        g['obs']+=x.reshape(-1,x.shape[-1]).T@flat;g['bias']+=flat.sum(0)
        dh=pr
        q=raw[:,idx]@w['left'].T
        # Training topology is a tree; each child occurs once.
        assert len(set(a.tolist()+b.tolist()))==2*len(a)
        dh[:,a]+=q;dh[:,b]+=q
    return g
