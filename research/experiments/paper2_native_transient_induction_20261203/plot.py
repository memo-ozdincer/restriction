from wave import *
from fractions import Fraction as Q
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.colors import TwoSlopeNorm
r=json.load(open(P/'wave-2-10-1.json'));wr=json.load(open(P/'same_context.json'));p,w=src(2,(1,0),1);assert hashfile(p)==r['source_sha']==wr['source_sha'];W=64;T=96
x=np.zeros((W+1,4));x[0,2:]=1;x[1:,0]=1;off=x@w['obs']+w['bias'];h=np.zeros((W+1,16));history=[h.copy()]
for t in range(T):h=np.tanh(h@w['self']+np.vstack([np.zeros((1,16)),h[:-1]])@w['near']+off);history.append(h.copy())
history=np.stack(history);carry=history[:,1:]@w['carry']+w['carry_b'][0];su=history[:,1:]@w['sum']+w['sum_b'][0];assert (carry[-1]>0).all() and (su[-1]<0).all()
fig,axs=plt.subplots(1,3,figsize=(10.5,3.7),layout='constrained',gridspec_kw={'width_ratios':[1.2,1,1]});ax=axs[0];im=ax.imshow(carry,origin='lower',aspect='auto',extent=[.5,W+.5,-.5,T+.5],cmap='RdBu',norm=TwoSlopeNorm(vmin=-15,vcenter=0,vmax=15));xx=np.arange(1,W+1);ax.plot(xx,xx+PHASE,'--',color='black',lw=1.1,label='certified phase');ax.set(title='A · Native carry wave',xlabel='Bit position',ylabel='Recurrent tick');ax.legend(loc='upper left',fontsize=7);fig.colorbar(im,ax=ax,label='carry logit',shrink=.8)
# Show the phase tube itself using rigorous box-derived logit ranges (plotted in float for display).
ax=axs[1];B=np.array([r['W'],*r['B']]);ks=np.arange(-1,PHASE+1)
for key,col in [('carry','#196d92'),('sum','#c96335')]:
 lu=np.array([lin(z,w[key][:,None]).ravel()+w[key+'_b'][0] for z in B]);ax.fill_between(ks,lu[:,0],lu[:,1],alpha=.5,color=col);ax.plot(ks,lu.mean(1),label=f'{key} logit',c=col,lw=1.3)
ax.axhline(0,ls=':',color='#555');ax.axvline(PHASE,ls='--',color='#555');ax.set(xlabel='Phase p = tick − position',ylabel='Logit interval',title='B · Exact slanted tube');ax.legend(fontsize=8,loc='center right');
ax=axs[2];raw=np.load(P/'same_context.npz');z=raw['final'];sm=z@w['sum']+w['sum_b'][0];ca=z@w['carry']+w['carry_b'][0];bad=raw['wrong'];ax.scatter(sm[~bad],ca[~bad],s=7,alpha=.2,color='#196d92');ax.scatter(sm[bad],ca[bad],s=7,alpha=.2,color='#c96335');
# The rectangles are projections of actual exact hidden regions, not trajectory samples.
z=B[-1];v0=lin(z,w['sum'][:,None]).ravel()+w['sum_b'][0];v1=lin(z,w['carry'][:,None]).ravel()+w['carry_b'][0];ax.add_patch(Rectangle((v0[0],v1[0]),*(np.array([v0[1]-v0[0],v1[1]-v1[0]])),ec='#196d92',facecolor='none',lw=2,label='Correct terminal box'))
for k,q in enumerate(wr['proofs']):
 s=np.array([float(Q(t[0])) for t in q['sum_logits']]);c=np.array([float(Q(t[0])) for t in q['carry_logits']]);ax.add_patch(Rectangle((s[0],c[0]),s[1]-s[0],c[1]-c[0],ec='#c96335',facecolor='none',lw=2,label='Wrong invariant box' if k==0 else None))
ax.axhline(0,ls=':',color='#555');ax.axvline(0,ls=':',color='#555');ax.set(title='C · Same input, wrong regions',xlabel='Sum logit',ylabel='Carry logit',xlim=(-16,16),ylim=(-16,16));ax.legend(loc='lower left',fontsize=7)
fig.suptitle('Certified native adder wave avoids wrong invariant regions',fontsize=12);fig.savefig(P/'native_wave.pdf');fig.savefig(P/'native_wave.png',dpi=220)
np.savez_compressed(P/'native_wave_trajectory.npz',history=history,carry=carry,sum=su,source_sha=r['source_sha'])
