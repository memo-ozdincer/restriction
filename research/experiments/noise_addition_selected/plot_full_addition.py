from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
p=Path(__file__).resolve().parent
a=json.loads((p/'results/summary.json').read_text())
b=json.loads((p/'frozen_long_width.json').read_text())['rows']
widths=[5,8,16,32,64,128,256]; ticks=[6,12,32,64,128,256,512]
fig,axs=plt.subplots(1,2,figsize=(10.2,4.6),sharey=True)
modes=[('fixed','Ordinary','#536172'),('noise10','Hidden noise σ=.10','#52a8a8'),('noise30','Hidden noise σ=.30','#087f8c'),('logit','Logit control','#b27c8d')]
for ax,kind in zip(axs,['random','propagate']):
 for mode,label,col in modes:
  vals=[]
  for j in range(3):
   v=[]
   for w,t in zip(widths,ticks):
    if w<64:v.append(100*a[mode][f'{w}-{kind}'][str(t)]['exact'][j])
    else:v.append(100*next(r for r in b if r['policy']==f'{mode}-{j}' and r['width']==w)['eval'][str(t)][kind]['exact'])
   vals.append(v)
  v=np.array(vals);ax.plot(widths,v.mean(0),'-o',lw=2,ms=4,color=col,label=label)
  if mode in ('fixed','noise30'):ax.fill_between(widths,v.min(0),v.max(0),color=col,alpha=.1)
 ax.set_xscale('log',base=2);ax.set_xticks(widths,labels=widths);ax.set_ylim(0,103)
 ax.set_title('Uniform operands: entire sum' if kind=='random' else 'Full-width carry stress: entire sum',loc='left',fontweight='semibold',fontsize=11)
 ax.set_xlabel('Operand width (bits)');ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.2)
axs[0].set_ylabel('Expected whole-word correctness (%)')
fig.suptitle('Full addition learned with a five-bit training limit',fontweight='bold',fontsize=14)
h,l=axs[0].get_legend_handles_labels();fig.legend(h,l,ncol=4,loc='upper center',bbox_to_anchor=(.5,.91),frameon=False,fontsize=9)
fig.text(.5,.015,'One selected competent base checkpoint, three paired continuation streams. All inference noise-free and matched in depth.',ha='center',fontsize=8)
fig.tight_layout(rect=[0,.05,1,.82]);fig.savefig(p/'whole_word_extrapolation.png',dpi=180,bbox_inches='tight')
