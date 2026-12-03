import gzip,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Circle
from run import ROOT,P
cases=json.load(gzip.open(P/'examples.json.gz','rt'));course=json.loads((ROOT/'courses/pinball-hard/course.json').read_text());e=next(x for x in cases if x['seed']==617003 and x['pair']==[150,200]);s=np.array(e['states']);cut=e['cut'];first=e['first_hit'][2]
fig,ax=plt.subplots(1,3,figsize=(11,4.75));colors=['#3664a3','#bd5c30','#28885d']
for i,a in enumerate(ax):
    for p in course['polygons']:a.add_patch(Polygon(p,fc='#dedfe2',ec='#686e72',lw=.5))
    a.add_patch(Circle(course['goal'][:2],course['goal'][2],fc='none',ec='#1a9b8f',lw=2));a.plot(*course['start'],'kx',ms=8)
    end=first+1 if i==2 else 601;t=s[:end,i,:2]
    if i!=2:a.plot(t[:,0],t[:,1],color=colors[i],lw=1,alpha=.8)
    else:
        a.plot(t[:cut+1,0],t[:cut+1,1],color=colors[0],lw=1.35);a.plot(t[cut:,0],t[cut:,1],color=colors[1],lw=1.35);a.scatter(*t[cut],s=45,color='black',zorder=8,marker='D');a.scatter(*t[-1],s=45,color='#1a9b8f',zorder=8)
    a.set(xlim=(0,1),ylim=(1,0),aspect='equal');a.axis('off');a.set_title(['Generation 150 alone\nFailed','Generation 200 alone\nFailed','150 → 200 at frame 160\nWon at frame 539'][i],fontsize=11)
fig.suptitle('Two failed controllers can compose a winning trajectory',fontweight='bold',fontsize=15);fig.text(.5,.03,'Original fixed60 seed 617003, test 1. Identical noise and exact native state at the switch. Diamond = handoff.',ha='center',fontsize=9);fig.tight_layout(rect=(0,.065,1,.91));fig.savefig(P/'case_617003.png',dpi=150,bbox_inches='tight')
