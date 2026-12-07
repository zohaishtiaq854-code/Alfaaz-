import pandas as pd, numpy as np, matplotlib
from common import APP, HERE, launch_args
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.family']=['Inter','DejaVu Sans']
d=pd.read_csv(HERE/'parkinsons.data'); d['s']=d.name.str.extract(r'(S\d+)')
g=d.groupby('s').mean(numeric_only=True)
panels=[('MDVP:Jitter(%)','Jitter (MDVP)',1),('MDVP:Shimmer(dB)','Shimmer (dB)',1),('HNR','HNR (dB)',1)]
# note: the dataset column labelled Jitter(%) holds a fraction; x100 gives percent
C={0:'#2a78d6',1:'#eb6834'}; N={0:'Healthy',1:'PD'}
fig,axs=plt.subplots(1,3,figsize=(6.6,1.5),dpi=220)
rng=np.random.default_rng(1)
for ax,(c,t,k) in zip(axs,panels):
    for i,st in enumerate([0,1]):
        y=g[g.status==st][c]*k; x=i+rng.uniform(-.16,.16,len(y))
        ax.scatter(x,y,s=16,color=C[st],alpha=.85,edgecolors='white',linewidths=.6,zorder=3)
        m=y.median(); ax.plot([i-.28,i+.28],[m,m],color='#222',lw=1.6,zorder=4)
    ax.set_xticks([0,1]); ax.set_xticklabels([f'Healthy\n(n={sum(g.status==0)})',f'PD\n(n={sum(g.status==1)})'],fontsize=10)
    ax.set_title(t,fontsize=10,color='#222'); ax.tick_params(axis='y',labelsize=9,colors='#555',length=0)
    ax.grid(axis='y',color='#e6e4dc',lw=.6); ax.set_axisbelow(True)
    for s in ['top','right','left']: ax.spines[s].set_visible(False)
    ax.set_xlim(-.55,1.55)
plt.tight_layout(w_pad=1.2); plt.savefig(str(HERE/'fig_voice_data.png'),bbox_inches='tight')
