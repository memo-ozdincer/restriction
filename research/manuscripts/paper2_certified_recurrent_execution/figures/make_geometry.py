"""Render archived bounds and trajectory observations; no model calls."""
import json
from pathlib import Path
from fractions import Fraction
import matplotlib.pyplot as plt
import numpy as np
ROOT=Path(__file__).resolve().parents[3]/"experiments"/"paper2_dt_window_20261203"
d=json.loads((ROOT/"certificate_expanded.json").read_text())
b=json.loads((ROOT/"bulk_certificate.json").read_text())
p=json.loads((ROOT/"probe.json").read_text())
plt.rcParams.update({"font.size":10,"pdf.fonttype":42,"axes.spines.top":False,"axes.spines.right":False})
fig,ax=plt.subplots(1,2,figsize=(8.5,3.15),layout="constrained")
for z,label,color in [(d,"Solved tiled region","#206a8b"),(b,"Unresolved homogeneous region","#b44b32")]:
 ax[0].plot([u["k"] for u in z["norms"]],[u["proved_norm"] for u in z["norms"]],'.-',label=label,color=color,ms=4)
ax[0].axhline(1,color=".4",ls="--",lw=1)
ax[0].set(yscale="log",xlabel="Number of recurrence steps",ylabel="Upper bound on nominal power norm",title="A  |  Multistep return")
ax[0].legend(frameon=False,fontsize=8)
for length,col in [(128,"#337d8d"),(512,"#b44b32")]:
 q=[x for x in p if x["width"]==length]
 ax[1].plot([x["t"] for x in q],[x["correct"][0]/length for x in q],"o-",color=col,label=f"Length {length}",ms=4)
ax[1].set(xlabel="Native recurrence tick",ylabel="Fraction with strictly correct margin",title="B  |  Native boundary-driven computation",ylim=(-.04,1.04))
ax[1].legend(frameon=False,fontsize=8)
fig.savefig(Path(__file__).parent/"dt_geometry.pdf")
