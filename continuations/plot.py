"""Recreate the paired learning curves using the recorded forecast files."""
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from verify import read,root,verify

data=verify()
x=[20,30,40,50]
random=np.array([[entry['mae']for entry in read(root/'results'/f'{n}.json')['curve'][-4:]]for n in range(201,211)])
active=[row['study_mae'] for row in data['curve']]
base="#112f3c"
fig,ax=plt.subplots(figsize=(9,4.5),layout="constrained")
fig.set_facecolor('white')
ax.set_axisbelow(True)
ax.grid(axis="y",color="#e1e9ec")
ax.spines[:].set_visible(False)
ax.tick_params(colors=base,length=0,pad=8,labelsize=11)
ax.set_xticks(x)
ax.set_xlim(18.5,58)
ax.set_xlabel("Total labels per trajectory",labelpad=10,fontsize=12,color=base)
ax.set_ylabel("Mean absolute error (eV/atom)",labelpad=10,fontsize=12,color=base)
ax.set_title('One starting point, eleven continuations',loc='left',fontsize=18,weight='bold',color=base,pad=17)
for line in random:
    ax.plot(x,line,lw=1.25,color="#c2ccd4",alpha=.93)
for series,name,color in [(random.mean(axis=0),'Random mean','#425a70'),(active,'V3','#007463')]:
    ax.plot(x,series,color=color,marker='o',lw=2.7,ms=6)
    ax.annotate(f'{name}\n{series[-1]:.4f}',(50,series[-1]),xytext=(12,0),textcoords='offset points',va='center',weight='bold',color=color,fontsize=11)
ax.margins(y=.18)
fig.savefig(root/'curves.png',dpi=176,bbox_inches='tight')
