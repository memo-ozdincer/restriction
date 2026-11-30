from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
d=json.loads((p/'results/noise_direct_long/results/summary.json').read_text())
ref=json.loads((p.parent/'noise_addition_selected/results/summary.json').read_text())['noise30']
ext=json.loads((p.parent/'noise_addition_selected/frozen_long_width.json').read_text())['rows']
fig,axs=plt.subplots(1,2,figsize=(10.2,5.4))
widths=[5,8,16,32,64,256];ticks=[6,12,32,64,128,512]
labels=[('direct32','Direct 32-bit, 1×','#9aa7b4'),('direct32x10','Direct 32-bit, 10×','#536172'),('curriculum','Width curriculum, 1×','#ba8a40'),('curriculumx10','Width curriculum, 10×','#9b6749')]
for key,label,c in labels:
 vals=np.array([[100*r['eval'][str(w)][str(t)]['exact'] for w,t in zip(widths,ticks)] for r in d[key]])
 axs[0].plot(widths,vals.mean(0),'-o',lw=2,ms=4,label=label,color=c)
vals=[]
for j in range(3):
 vals.append([100*(ref[f'{w}-random'][str(t)]['exact'][j] if w<64 else next(r for r in ext if r['policy']==f'noise30-{j}' and r['width']==w)['eval'][str(t)]['random']['exact']) for w,t in zip(widths,ticks)])
v=np.array(vals);axs[0].plot(widths,v.mean(0),'-o',lw=2.5,ms=4,label='Short noise .3, 1×',color='#087f8c')
axs[0].fill_between(widths,v.min(0),v.max(0),alpha=.1,color='#087f8c')
axs[0].set_xscale('log',base=2);axs[0].set_xticks(widths,labels=widths);axs[0].set_xlabel('Operand width (bits)');axs[0].set_ylabel('Whole-word expected correctness (%)');axs[0].set_title('Ordinary long-input training vs short-noise',loc='left',fontsize=10,fontweight='semibold')
axs[0].legend(loc='upper center',bbox_to_anchor=(.5,-.20),ncol=2,fontsize=8,frameon=False)
# NAND frozen data shape inspect independently.
nand=json.loads((p.parent/'noise_nand_tree/frozen_stretch.json').read_text())
print('nand keys',nand.keys())
shapes=['full-10','full-12','irregular-64','irregular-256']
modes=[('fixed','Ordinary','#536172'),('noise10','Noise .1','#52a8a8'),('noise30','Noise .3','#087f8c'),('logit','Logit','#b27c8d')]
xx=np.arange(len(shapes));bw=.19
for j,(m,label,c) in enumerate(modes):
 vals=[100*np.mean([r['eval'][k]['4D+4']['exact'] for r in nand['rows'] if r['mode']==m]) for k in shapes]
 axs[1].bar(xx+(j-1.5)*bw,vals,width=bw,label=label,color=c)
axs[1].set_xticks(xx,labels=['Depth 10','Depth 12','Irregular\n64 leaves','Irregular\n256 leaves'])
axs[1].set_ylabel('Expected correct expression (%)');axs[1].set_title('NAND: trained on trees of depth ≤3',loc='left',fontsize=10,fontweight='semibold')
axs[1].legend(loc='upper center',bbox_to_anchor=(.5,-.20),ncol=2,fontsize=8,frameon=False)
for ax in axs:
 ax.set_ylim(0,103);ax.grid(axis='y',alpha=.2);ax.spines[['top','right']].set_visible(False)
fig.suptitle('Noise-trained computations extrapolate beyond the training domain',fontweight='bold',fontsize=13)
fig.text(.5,.012,'Matched clean inference; addition: one selected base, 3 paired continuations; NAND: 4 paired initializations.',ha='center',fontsize=8)
fig.tight_layout(rect=[0,.16,1,.92]);fig.savefig(p/'generalization_comparison.png',dpi=180,bbox_inches='tight')
