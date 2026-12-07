import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from common import APP, HERE, launch_args
plt.rcParams['font.family']=['Inter','DejaVu Sans']
labels=['No vocab., exact','No vocab., fuzzy','Vocab., exact','Vocab. + fuzzy','Alfaaz (full)']
first=[2,2,17,34,34]; clar=[0,2,0,0,19]; n=55
fig,ax=plt.subplots(figsize=(4.6,1.6),dpi=200)
y=range(len(labels))[::-1]
B,O,G='#2a78d6','#eb6834','#d6d4ce'
for yi,f,c in zip(y,first,clar):
    nu=n-f-c; gap=0.25
    ax.barh(yi,f,color=B,height=.68); ax.barh(yi,c,left=f+(gap if f else 0),color=O,height=.68)
    ax.barh(yi,nu,left=f+c+(gap if f else 0)+(gap if c else 0),color=G,height=.68)
    if f>=6: ax.text(f/2,yi,str(f),ha='center',va='center',color='white',fontsize=9,fontweight='bold')
    if c>=6: ax.text(f+c/2,yi,str(c),ha='center',va='center',color='white',fontsize=9,fontweight='bold')
    if nu>=6: ax.text(f+c+nu/2,yi,str(nu),ha='center',va='center',color='#222',fontsize=9,fontweight='bold')
ax.set_yticks(list(y)); ax.set_yticklabels(labels,fontsize=8.5)
ax.set_xlim(0,n); ax.set_xticks([0,11,22,33,44,55]); ax.tick_params(axis='x',labelsize=8.5,colors='#555')

for s in ['top','right','left']: ax.spines[s].set_visible(False)
ax.tick_params(axis='y',length=0)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=B,label='Understood first time'),Patch(color=O,label='Clarified'),Patch(color=G,label='Not understood')],
  loc='lower center',bbox_to_anchor=(0.4,1.0),ncol=3,frameon=False,fontsize=8.5,handlelength=1,columnspacing=1)
plt.tight_layout(); plt.savefig(str(HERE/'fig_results.png'),bbox_inches='tight')
