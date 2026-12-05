from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
P=Path(__file__).parent
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":9,"pdf.fonttype":42})
fig,axs=plt.subplots(1,2,figsize=(7.2,2.7),layout="constrained",sharey=True)
for ax,labels,counts,c,title in [
    (axs[0],["BFJ","Missing control","+ Holder","+ Pairing","+ Two-surplus"],[2376038,3300218,3677893,4939753,6129653],"#256c88","Structural family"),
    (axs[1],["Coordinate","All hyperplanes","+ Transpose","+ BFJ/MC"],[6298991,7894241,8607696,8646568],"#b56e32","Projection family"),
]:
    val=np.array(counts)/9999360*100
    ax.barh(np.arange(len(labels)),val,color=c,alpha=.9)
    ax.set_yticks([]);ax.invert_yaxis();ax.set_xlim(0,100);ax.set_xlabel("Tight GL(5) bounds (%)");ax.set_title(title,weight="bold")
    for i,(l,v) in enumerate(zip(labels,val)):
        ax.text(2,i,l,va="center",color="white",fontsize=8,weight="bold")
        ax.text(v+1,i,f"{v:.1f}",va="center",fontsize=8)
    ax.grid(axis="x",alpha=.15);ax.set_axisbelow(True)
fig.savefig(P/"bound_families.pdf",bbox_inches="tight");plt.close(fig)
labels=["6/k4","6/k5","7/k4","7/k5","8/k4"]
base=np.array([.041,.0373,1.9314,1.8168,18.3734])
warm=np.array([.0124,.00135,1.5254,.0694,26.6548]);setup=np.array([.0381,1.9642,.3134,70.6867,2.0939])
x=np.arange(len(labels));fig,ax=plt.subplots(figsize=(6.8,2.8),layout="constrained")
ax.bar(x-.26,base,.24,label="Baseline search",color="#65758a")
ax.bar(x,warm,.24,label="Quotient warm search",color="#256c88")
ax.bar(x+.26,warm+setup,.24,label="Build + search sum",color="#b56e32")
ax.set_yscale("log");ax.set_xticks(x,labels);ax.set_ylabel("Seconds (log scale)");ax.set_xlabel("Wire count / projection rank")
ax.legend(frameon=False,fontsize=8,ncols=3,loc="upper left");ax.grid(axis="y",alpha=.18)
fig.savefig(P/"search_cost.pdf",bbox_inches="tight")
