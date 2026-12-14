"""Generate vector artwork in the repository. Pass --png for submission resolution."""
import numpy as np,pandas as pd,matplotlib.pyplot as plt,sys
from pathlib import Path
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'font.family':'DejaVu Sans','svg.hashsalt':'wave-v11'})
dest=Path('../figures');dest.mkdir(exist_ok=True)
def save(i):
 fig.legend(*axs[0].get_legend_handles_labels(),loc='lower center',ncol=3,frameon=False,fontsize=9)
 fig.tight_layout(rect=(0,.10,1,1))
 fig.savefig(dest/f'Figure_{i}.svg',metadata={'Date':None})
 if '--png' in sys.argv:fig.savefig(dest/f'Figure_{i}.png',dpi=600)
 plt.close(fig)
def style(ax,title):
 ax.set_title(title,loc='left',size=10,weight='bold',pad=10)
 ax.set_axisbelow(True);ax.grid(axis='y',color='#d9dee1',lw=.6);ax.tick_params(length=0,pad=5)
colors=['#084b65','#bd4a20','#63578b']
names=['Long on frequent','Long on infrequent','Scrambled']
dfs=[pd.concat([pd.read_csv('../'+s+'_'+k+'.csv') for k in ['notice','matched']]) for s in ['daily','retail']]
for f in [1,2]:
 fig,axs=plt.subplots(1,2,figsize=(7.1,3.55),sharey=True)
 for ax,d,title,length in zip(axs,dfs,['A   Aisle transfers (91 days)','B   Replenishments (49 weeks)'],[7,5]):
  style(ax,title)
  n=len(d)//7
  rng=np.random.default_rng(20261214)
  ids=((rng.integers(n,size=(10000,(n+length-1)//length,1))+np.arange(length))%n).reshape(10000,-1)[:,:n]
  for j,(m,col,name,mk,ls) in enumerate(zip([1,5,6],colors,names,['o','s','^'],['-','--',':'])):
   a=d[d['mode']==m].sort_values('id')
   if f==1:
    z=a[['h0','hB1','hB2']].to_numpy();v=z.mean(axis=0)
    lo,hi=np.quantile(z[ids].mean(axis=1),[.025,.975],axis=0)
    ax.errorbar(np.arange(3)+.055*(j-1),v,yerr=np.maximum(0,[v-lo,hi-v]),color=col,marker=mk,label=name,lw=1.5,ls=ls,ms=5,capsize=3)
    ax.set(ylim=(-.25,10.5),xticks=[0,1,2],xlabel='Extra time (ticks)')
   else:
    x=np.arange(11);y=[100*(a.hB1<=i).mean() for i in x]
    ax.step(x,y,where='post',color=col,lw=1.8,ls=ls,label=name);ax.plot(2,y[2],marker=mk,color=col,ms=5)
    ax.set(ylim=(-3,104),xlim=(0,10.2),xticks=range(0,11,2),xlabel='Available notice (ticks)')
  if f==2:ax.axvline(2,color='grey',lw=.8,ls=':',zorder=0)
 axs[0].set_ylabel('Mean minimum notice (ticks)' if f==1 else 'Batches meeting target (%)')
 save(f)
p=pd.read_csv('portfolio.csv');a=p.query('n>24 & mode==1')
fig,axs=plt.subplots(1,2,figsize=(7.1,3.5),sharey=True)
for ax,h in zip(axs,[0,10]):
 style(ax,'A   No warning' if h==0 else 'B   Ten minutes of warning')
 z=a[a.h==h].sort_values(['upper','lower']);x=np.arange(1,len(z)+1)
 ax.vlines(x,z.lower,z.upper,color='#b5bfc4',lw=1)
 ax.scatter(x,z.upper,s=12,marker='o',label='Feasible peak loss',color=colors[0])
 ax.scatter(x,z.lower,s=9,marker='_',label='Lower bound',color=colors[1])
 ax.set(xlabel='Cohort rank by peak loss',xticks=[1,25,50,75,105],ylim=(-1,26))
axs[0].set_ylabel('Orders');save(3)
a=pd.read_csv('stress.csv')
fig,axs=plt.subplots(1,2,figsize=(7.1,3.55),sharey=True)
for ax,x,title in zip(axs,[a[a.rep==0],a[a.rep>0]],['A   Planned durations','B   Random overruns']):
 style(ax,title)
 for name,col,ls in zip(['notice10','notice5','notice0'],colors,['-','--',':']):
  k=np.arange(21);y=[100*(x[name]>i).mean() for i in k]
  ax.step(k,y,where='post',color=col,ls=ls,lw=1.8,label=name.replace('notice','')+' min notice')
 ax.set(xticks=[0,5,10,15,20],xlabel='Shortfall threshold (orders)')
axs[0].set_ylabel('Share above threshold (%)');save(4)
