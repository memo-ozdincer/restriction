from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parent
first=root.parent/'noise_aggressive_panel/results/noise_cross_domain/results'
ext=root/'results/noise_arithmetic_extrapolation/results'
modes=[('fixed','Ordinary','#536172'),('noise03','Hidden σ=.03','#9aa7b4'),('noise10','Hidden σ=.10','#52a8a8'),('noise30','Hidden σ=.30','#087f8c'),('logit','Logit control','#b27c8d')]
fig,axs=plt.subplots(1,2,figsize=(10,4.6),sharey=True)
widths=[5,8,16,32,64,128,256]
for ax,kind in zip(axs,['balanced','propagate']):
 for mode,label,c in modes:
  vals=[]
  for seed in range(42,46):
   a=json.loads((first/f'{mode}-{seed}.json').read_text())['eval'];b=json.loads((ext/f'{mode}-{seed}.json').read_text())['eval']
   vals.append([100*(a[f'{w}-{kind}'][str(t)]['exact'] if w<64 else b[f'{w}-{kind}'][str(t)]['exact']) for w,t in zip(widths,[6,12,32,64,128,256,512])])
  vals=np.asarray(vals)
  ax.plot(widths,vals.mean(0),'-o',lw=2,ms=4,color=c,label=label)
  if mode in ('fixed','noise30'):ax.fill_between(widths,vals.min(0),vals.max(0),color=c,alpha=.12)
 ax.set_xscale('log',base=2);ax.set_xticks(widths,labels=widths);ax.set_ylim(0,103);ax.grid(axis='y',alpha=.2)
 ax.spines[['top','right']].set_visible(False);ax.set_xlabel('Operand width (bits)')
 ax.set_title('Balanced carry lengths' if kind=='balanced' else 'Carry must propagate through every bit',loc='left',fontweight='semibold',fontsize=11)
axs[0].set_ylabel('Exact expected carry-out accuracy (%)')
fig.suptitle('Training on five-bit arithmetic, testing up to 256 bits',fontweight='bold',fontsize=14)
handles,labels=axs[0].get_legend_handles_labels()
fig.legend(handles,labels,ncol=5,loc='upper center',bbox_to_anchor=(.5,.91),frameon=False,fontsize=8.5)
fig.text(.5,.015,'All inference noise-free; ticks = 6, 12, 32, 64, 128, 256, 512. Four paired seeds; shaded ranges are min–max.',ha='center',fontsize=8)
fig.tight_layout(rect=[0,.05,1,.82]);fig.savefig(root/'arithmetic_length_extrapolation.png',dpi=180,bbox_inches='tight')
