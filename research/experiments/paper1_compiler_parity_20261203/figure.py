import gzip,json,statistics
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
H=Path(__file__).resolve().parent; d=json.load(gzip.open(H/'live.json.gz'))
colors={'neural8':'#345c8a','pyzx8':'#ad7833','pyzx50_top8':'#377d72'}
labels={'neural8':'Neural, eight + compile all','pyzx8':'PyZX default, eight + compile all','pyzx50_top8':'PyZX default, fifty + compile eight'}
fig, axes=plt.subplots(1,2,figsize=(7.4,3.2))
for ax,pp,title in zip(axes,([d['panels'][0]],d['panels'][1:]),('Locked GL(8,2), 100 maps','Public 9/12/15 wires, 108 maps')):
    for m in labels:
        r=[q for p in pp for q in p['runs'] if q['method']==m]
        x=[sum(q['seconds'] for q in r if q['rep']==i)for i in [0,1]]
        y=statistics.mean(q['mean'] for q in r)
        mid=statistics.mean(x)
        ax.errorbar(mid,y,xerr=[[mid-min(x)],[max(x)-mid]],fmt='o',markersize=7,color=colors[m],capsize=2,label=labels[m])
    ax.set_title(title,fontsize=10)
    ax.grid(alpha=.18)
    ax.spines[['right','top']].set_visible(False)
    ax.set(xlabel='Warm end-to-end CPU seconds ↓',ylabel='Mean verified CNOT count ↓')
    ax.tick_params(labelsize=8)
axes[0].legend(loc='best',fontsize=7,frameon=False)
fig.tight_layout();fig.savefig(H/'public_parity.pdf',bbox_inches='tight');fig.savefig(H/'public_parity.svg',bbox_inches='tight');fig.savefig(H/'public_parity.png',dpi=180,bbox_inches='tight')
