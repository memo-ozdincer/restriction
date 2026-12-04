import argparse,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
a=argparse.ArgumentParser();a.add_argument('--source',type=Path,default=P/'summary.json');a.add_argument('--out',type=Path,default=P/'frozen_recovery');a=a.parse_args()
d=json.loads(a.source.read_text())
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none'})
st={'frozen':('#666666','Released progressive'),'clean':('#2864a0','Clean continuation'),'noise':('#b2182b','Noise continuation')}
f,ax=plt.subplots(1,2,figsize=(7.6,3.5))
n=d['shared_pre_correct'];assert n==32
for m,(c,label) in st.items():
    y=np.array(d['arms'][m]['relative-2.0']['common']['exact_curve'])
    e=np.array(d['arms'][m]['relative-2.0']['common']['errors_curve'])
    ax[0].plot(np.arange(len(y)),y,c=c,label=label,lw=1.9)
    ax[1].plot(np.arange(len(e)),e,c=c,label=label,lw=1.9)
for a0 in ax:a0.set_xlabel('Loops after single 2×-norm perturbation');a0.set_xlim(0,32);a0.grid(axis='y',alpha=.3)
ax[0].set_ylabel('Exact complete rows (of 32)');ax[0].set_ylim(0,33);ax[0].set_title('A. Exact recovery',loc='left',fontsize=11,fontweight='semibold');ax[0].axhline(32,c='#dddddd')
ax[1].set_ylabel('Total incorrect bits');ax[1].set_title('B. Residual errors',loc='left',fontsize=11,fontweight='semibold')
h,l=ax[0].get_legend_handles_labels();f.legend(h,l,loc='upper center',ncol=3,frameon=False,bbox_to_anchor=(.52,1.02),fontsize=9)
f.subplots_adjust(left=.1,right=.97,bottom=.19,top=.78,wspace=.35)
for s in ('.png','.pdf','.svg'):f.savefig(str(a.out)+s,dpi=190,bbox_inches='tight')
