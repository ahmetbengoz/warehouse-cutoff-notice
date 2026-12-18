"""Reproduce the counts, exact solutions, plots and machine-specific timings."""
import pandas as pd,numpy as np,hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
out=Path('output');out.mkdir(exist_ok=True)
keys=['id','mode','h','step','phase']
def read(name):return pd.read_csv(name+'.csv')
def pair(d):
 x=d.query('wait==0').set_index(keys).ub.rename('N')
 y=d.query('wait==1').set_index(keys).ub.rename('W')
 df=pd.concat([x,y],axis=1).sort_index()
 assert df.notnull().all().all() and (df.N>=df.W).all()
 df['gain']=df.N-df.W
 return df
def compact(name,df):
 df.to_csv(out/(name+'.csv'))
 print(name,hashlib.sha256((out/(name+'.csv')).read_bytes()).hexdigest())
def slots(name,partial):
 d=read(name);j=read(partial);assert (d.lb==d.ub).all() and (j.lb==j.ub).all()
 s=pair(d);s['I']=j.set_index(keys).ub
 assert ((s.gain>0)==s.I.notna()).all()
 s.I=s.I.fillna(s.N).astype(int);assert (s.W<=s.I).all() and (s.I<=s.N).all()
 compact(name,s)
 s['pos']=s.gain>0;s['mid']=s.W<s.I;s['start']=s.I<s.N
 print(name,len(s),s.sum().to_dict(),s[s.pos].reset_index().id.nunique(),int((s.mid&s.start).sum()))
 print(s.groupby(['mode','h','step']).agg(total=('N','size'),gains=('pos','sum'),peak=('gain','max'),orders=('gain','sum'),interior=('mid','sum')).to_string())
 print('gain counts',s.gain.value_counts().sort_index().to_dict())
 return s
a=slots('small','initial');b=slots('jitter','displaced')
print('joint',pd.crosstab(a.pos,b.pos))
for name in ['N','I','W']:assert (b[name]>=a[name]).all()
print('joint cohorts with gains across both models',len(set(a.query('pos').reset_index().id)&set(b.query('pos').reset_index().id)))
print('at least one winning phase, all winning phases',a.pos.groupby(level=keys[:-1]).any().sum(),a.pos.groupby(level=keys[:-1]).all().sum())
print('688',a.loc[688,1,10,5,2].to_dict(),b.loc[688,1,10,5,2].to_dict())
print('mid examples',a[a.mid].nlargest(4,'gain'))
def finish(name,step):
 z=read(name);first=z.query('variant==0')
 print(name,'raw solved',len(first),sum(first.ub==first.lb))
 add=read('retry').query(step)
 d=pd.concat([first[first.lb==first.ub],add]).sort_values(keys+['wait'])
 assert not d.duplicated(keys+['wait']).any() and len(d)==len(first) and (d.lb==d.ub).all()
 for df in [first,add]:
  print('Timing n, median, 95%, max, total sec',len(df),df.us.median()/1e6,df.us.quantile(.95)/1e6,df.us.max()/1e6,df.us.sum()/1e6,'nodes',df.expanded.sum(),'prunes',df.pruned.sum())
 return d
l=pair(finish('large','step>0'));compact('large',l)
print('large',l.groupby('step').sum(),l.query('gain>0'))
d=finish('dense','step==0')
o=pd.read_csv('../extension/portfolio.csv').query('n>=25')
x=d.merge(o,on=['id','mode','h'])
assert (x.ub<=x.upper).all() and (x.lb>=x.lower).all() and (x.initial==x.upper).all()
print('dense',x.groupby(['mode','h'])[['frequency','density','greedy','upper','lower','ub']].sum())
print('old closed, better, max delta',int(sum(x.upper==x.lower)),sum(x.ub<x.upper),(x.upper-x.ub).max(),x.search_ms.sum())
p=d.pivot(index=['id','mode'],columns='h',values='ub')
p['gain']=p[0]-p[10];print('strict',p[p.gain>0].groupby('mode').size(),p.groupby('mode').sum())
compact('dense',p)
print('ablation dense',read('dense').groupby('variant')[['expanded','checks','us','pruned']].sum())
z=read('random');assert (z.lb==z.ub).all()
r=pair(z[z.variant==0]);compact('random',r)
print('synthetic',r[r.gain>0].groupby(['mode','h']).size())
ww=z[z.wait==1];q=ww.pivot(index=keys,columns='variant',values='ub');assert (q[0]==q[1]).all()
print('jump',ww.groupby('variant')[['checks','skipped','expanded','us']].sum())
print(ww.groupby(['n','variant'])[['checks','expanded','us']].sum())
for name in ['small','jitter']:
 print(name,read(name).groupby('wait')[['expanded','checks','skipped','us']].sum())
print('rows',sum(len(read(n)) for n in ('small','jitter','initial','displaced','random','dense','large','retry')))
plt.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#71808a','text.color':'#122d43','axes.labelcolor':'#122d43','svg.fonttype':'none'})
def save(fig,k):
 for ext in ('eps','png'):fig.savefig(out/f'Fig{k}.{ext}',dpi=600,bbox_inches='tight',pad_inches=.05)
 plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(7,3.2),sharey=True)
colors=['#135973','#a74015']
for k,ax in enumerate(axes):
 for j,data in enumerate((a,b)):
  vals=data.loc[data.index.get_level_values('mode')==k].groupby(['h','step']).pos.mean().values*100
  bars=ax.barh(np.arange(6)+(j-.5)*.37,vals,height=.35,color=colors[j],label=['Scheduled minutes','With ±1 minute'][j])
  for bar,v in zip(bars,vals):ax.text(v+.25,bar.get_y()+.17,f'{v:.1f}',va='center',fontsize=8)
 ax.set_yticks(range(6),['5 / 5','5 / 10','5 / 15','10 / 5','10 / 10','10 / 15'])
 ax.set_title(['a   Handling only','b   Handling and travel'][k],loc='left',weight='bold',fontsize=10)
 ax.set_xlim(0,16);ax.set_xticks([0,5,10,15]);ax.set_xlabel('Cases benefiting from waiting (%)')
axes[0].invert_yaxis();axes[0].set_ylabel('Warning / spacing (minutes)')
fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=2,frameon=False,bbox_to_anchor=(.5,-.13))
save(fig,1)
fig,ax=plt.subplots(figsize=(6.8,2.7))
for mode in (0,1):
 f=p.loc[p.index.get_level_values('mode')==mode].gain.value_counts().sort_index()
 N=np.arange(p.gain.max()+1);v=f.reindex(N,fill_value=0)
 bars=ax.bar(N+(mode-.5)*.42,v,width=.40,label=['Handling only','Handling and travel'][mode],color=colors[mode])
 for x,y in zip(N,v):
  if y:ax.text(x+(mode-.5)*.42,y+.6,str(y),ha='center',fontsize=8)
ax.set_xticks(N);ax.set_xlabel('Reduction in optimal peak shortfall with ten minutes of warning (orders)')
ax.set_ylabel('Large cohorts');ax.set_ylim(0,1.18*p.groupby('mode').gain.value_counts().max());ax.legend(frameon=False,loc='upper right')
save(fig,2)
