from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
p=root/'results/internal_compute_puzzle/results'
ticks=[3,6,9,12,18]
modes=[('fixed','Ordinary','#536172'),('hidden_noise','Hidden noise','#087f8c'),('hidden_noise-switch','Hidden noise → ordinary','#83b5b0'),('variable','Variable depth','#c97922'),('logit_noise','Action-logit noise','#8c6aaa')]
fig,axs=plt.subplots(2,2,figsize=(9.4,6.8),sharex=True,sharey=True)
for ax,(split,title) in zip(axs.flat,[('same','Familiar scale'),('longer','Longer corridors'),('deeper','More junctions'),('long','Very long corridors')]):
    for mode,label,c in modes:
        rows=[json.loads((p/f'{mode}-{seed}.json').read_text()) for seed in range(42,46)]
        vals=np.array([[100*r['eval'][split][str(t)]['exact_mean_success'] for t in ticks] for r in rows])
        ax.plot(ticks,vals.mean(0),'-o',color=c,label=label,lw=2,ms=4)
        if mode in ('fixed','hidden_noise'):
            ax.fill_between(ticks,vals.min(0),vals.max(0),color=c,alpha=.10)
    ax.axvline(6,ls='--',lw=1,color='#999999')
    ax.set_title(title,loc='left',fontweight='semibold')
    ax.set_xticks(ticks)
    ax.set_ylim(0,103)
    ax.grid(axis='y',alpha=.18)
    ax.spines[['top','right']].set_visible(False)
for ax in axs[:,0]:ax.set_ylabel('Exact success probability (%)')
for ax in axs[1]:ax.set_xlabel('Inference recurrent ticks')
handles,labels=axs[0,0].get_legend_handles_labels()
fig.legend(handles,labels,loc='upper center',bbox_to_anchor=(.5,.955),ncol=3,frameon=False,fontsize=9)
fig.suptitle('Internal-noise training improves computation-depth extrapolation',fontsize=14,fontweight='bold',y=.995)
fig.text(.5,.014,'All evaluations are noise-free. Mean of four paired seeds; shading is min–max for ordinary and hidden-noise arms.',ha='center',fontsize=8)
fig.tight_layout(rect=[0,.035,1,.88])
fig.savefig(root/'compute_depth_extrapolation.png',dpi=180,bbox_inches='tight')
