from pathlib import Path
import itertools
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
P=Path(__file__).parent
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"pdf.fonttype":42})
fig,ax=plt.subplots(1,3,figsize=(7.2,2.05),layout="constrained")
def graph(a,xy,edges,title,bad=False):
    xy=np.array(xy,float)
    for i,j in edges:
        a.plot(*xy[[i,j]].T,color="#65758a",lw=1.4,zorder=1)
    a.scatter(*xy.T,s=80,color="#b94c30" if bad else "#256c88",edgecolors="white",lw=.7,zorder=2)
    a.set_title(title,fontweight="bold",color="#9d3823" if bad else "#18556e",fontsize=9)
    a.set_aspect("equal");a.axis("off")
graph(ax[0],[(0,0),(1,0),(2,0),(3,0)],[(0,1),(1,2),(2,3)],"$P_4$: positive")
theta=np.arange(5)*2*np.pi/5+np.pi/2
xy=np.c_[np.cos(theta),np.sin(theta)]
graph(ax[1],xy,[(i,(i+1)%5) for i in range(5)],"$C_5$: positive")
graph(ax[2],[(0,0),(1,0),(2,0),(3,0),(4,0)],[(i,i+1) for i in range(4)],"$P_5$: negative",True)
fig.savefig(P/"graph_classes.pdf",bbox_inches="tight");plt.close(fig)
n=np.arange(2,65)
a=np.maximum(0,np.ceil(n*(n-1)/4)-n+1)
fig,ax=plt.subplots(figsize=(6.5,2.8),layout="constrained")
ax.plot(n,a,label=r"Exact $A(P_n)$",color="#256c88",lw=2)
x=n[n>=5]
ax.plot(x,(x-2)*(x-3)/2,label="Broom lower bound",color="#b94c30",lw=2)
ax.plot(x,x*(x-1)/2-1,label="General upper bound",color="#66788a",ls="--",lw=1.7)
ax.set(xlabel="Hardware vertices",ylabel="Anticipation budget");ax.legend(frameon=False);ax.grid(alpha=.18)
fig.savefig(P/"anticipation.pdf",bbox_inches="tight")
