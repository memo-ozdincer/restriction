from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42})
c1="#187C93";c2="#B35D42";c3="#323D52"
# Values are locked report aggregates, not newly measured runs.
fig,ax=plt.subplots(1,2,figsize=(9,3.2),layout="constrained")
labels=["50 raw→1 finish\n(neural)","8→8\n(neural)","50→8\n(PyZX)"]
ax[0].bar(range(3),[18.31,18.26,18.02],color=[c3,c1,c2]);ax[0].set_ylim(17.5,19);ax[0].set_ylabel("Mean CNOT count (lower is better)")
ax[0].set_xticks(range(3),labels);ax[0].set_title("A · Locked GL8 (100 roots)")
for j,v in enumerate([18.31,18.26,18.02]):ax[0].text(j,v+.035,f"{v:.2f}",ha="center")
B=np.array([.186,.371,.743]);times=[[.149,.147,.144],[.288,.282,.279],[.652,.653,.637]];q=[18.917,18.469,18.25];rt=[[.099,.099,.098],[.198,.197,.197],[.368,.370,.361]];rq=[19.719,19.141,18.552]
for i in range(3):
 ax[1].scatter(times[i],np.repeat(q[i],3),color=c1,s=30,marker="o",label="Calibrated" if i==0 else None)
 ax[1].scatter(rt[i],np.repeat(rq[i],3),color=c3,s=30,marker="s",label="Restricted" if i==0 else None)
 ax[1].axvline(B[i],color="#aaa",ls=":",lw=.9)
ax[1].scatter([.377,.370,.368],[18.406]*3,color=c2,s=35,marker="D",label="Fixed PyZX50-top8")
ax[1].set_xlabel("Warm wall time (s / 64 roots)");ax[1].set_ylabel("Held-out mean gates (192 roots)");ax[1].legend(fontsize=8);ax[1].set_title("B · Prospectively locked budgets")
fig.savefig(P/"allocation.pdf");plt.close(fig)
fig,ax=plt.subplots(figsize=(7,3.2),layout="constrained");width=.18;xx=np.arange(2)
Y=np.array([[1797,10841,13684,15844],[48771,1907851,2376038,3300218]],float)/np.array([20160,9999360])[:,None]*100
for i,(l,c) in enumerate(zip(["Changed rows","Missing control","Literal LMC","Maximum"],["#9CA7AF",c1,c3,c2])):
 bars=ax.bar(xx+(i-1.5)*width,Y[:,i],width,label=l,color=c)
 for b,v in zip(bars,Y[:,i]):ax.text(b.get_x()+b.get_width()/2,v+.9,f"{v:.1f}",ha="center",fontsize=8)
ax.set_xticks(xx,["GL(4): 20,160","GL(5): 9,999,360"]);ax.set_ylabel("Exact lower bound (%)");ax.set_ylim(0,90);ax.legend(ncol=2,fontsize=8,loc="upper right");fig.savefig(P/"bounds.pdf");plt.close(fig)
fig,ax=plt.subplots(1,2,figsize=(8.5,3.1),layout="constrained")
baseline=[3162,31572,14.169];new=[855,7728,7.119]
names=["Neural\ndecisions","Outer chunk\ncompiles","Total\nwall"]
x=np.arange(3)
ax[0].bar(x-.17,[100]*3,.34,color=c3,label="Exhaustive");ax[0].bar(x+.17,100*np.array(new)/baseline,.34,color=c1,label="Certified")
for i,v in enumerate(new):ax[0].text(i+.17,100*v/baseline[i]+2,f"{100*v/baseline[i]:.1f}%",ha="center",fontsize=9)
ax[0].set_xticks(x,names);ax[0].set_ylabel("Exhaustive constrained cost (%)");ax[0].legend(fontsize=9);ax[0].set_ylim(0,113);ax[0].set_title("A · Exact same 24 finalists")
ax[1].bar(np.arange(3),[3690,3705,3705],color=[c2,c3,c1]);ax[1].set_ylim(3650,3730);ax[1].set_xticks(np.arange(3),["Unrestricted\nall","Constrained\nall","Certified\nconstrained"]);ax[1].set_ylabel("Best gate totals (3 roots)");ax[1].set_title("B · Constraint cost")
for i,v in enumerate([3690,3705,3705]):ax[1].text(i,v+2,str(v),ha="center")
fig.savefig(P/"pruning.pdf");plt.close(fig)
