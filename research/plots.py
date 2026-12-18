from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np,pandas as pd
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#71808a','text.color':'#122d43','axes.labelcolor':'#122d43','legend.frameon':False})
blue='#115770';orange='#ae421b';green='#327754'
def save(f,n):
 for ext in ('eps','png'):f.savefig('Figure_'+str(n)+'.'+ext,dpi=500,bbox_inches='tight',pad_inches=.05)
 plt.close(f)
def make(t1,t2):
 f,(a,b)=plt.subplots(1,2,figsize=(7.1,2.77),layout='constrained')
 for ax,t in zip((a,b),(t1,t2)):
  ax.set_title(t,fontsize=10,loc='left',fontweight='bold',pad=10)
  ax.grid(axis='y',color='#d9e3eb',linewidth=.6);ax.set_axisbelow(True)
 return f,a,b
c=pd.read_csv('curves.csv');z=pd.read_csv('features.csv').query('h==5').set_index('key')
for name in 'NW':
 for r in [0,1]:
  j=c[c[name]<=r].groupby('key').h.min()
  assert (j.loc[z.index]==z['h'+name.lower()+('1' if r else '')]).all()
x=c[c.key=='A41_1_5_2_5'];print(x)
print(len(c),len(z),len(c[c.N>c.W]),c[c.N>c.W].key.nunique())
f,a,b=make('A   A tight calendar','B   Warning saved at zero loss')
for v,m,k,t in [('N','o',blue,'Dispatch'),('W','s',orange,'Waiting')]:
 a.plot(x.h,x[v],marker=m,color=k,drawstyle='steps-post',label=t,markersize=(6 if v=='N' else 3),lw=(2.6 if v=='N' else 1.3))
a.set(yticks=[0,1],xlabel='Warning (minutes)',ylabel='Peak shortfall (orders)',xticks=[0,2,4,6,8,10]);a.legend()
v=(z.hn-z.hw).value_counts()
b.bar(range(1,5),v.loc[1:5],color=blue,width=.66)
for i in range(1,5):b.text(i,v[i]+18,str(v[i]),ha='center')
b.set(xlabel='Minutes saved',ylabel='Calendar count',ylim=(0,1050),xticks=[1,2,3,4])
save(f,3)
v=pd.read_csv('width.csv')
f,a,b=make('A   Same 32 jobs, new encoding','B   Waiting policy at 4,000 visits')
s=v[v.n==32].groupby('b').oracle_ms.median()
a.semilogy(s.index,s.values,color=blue,marker='o')
a.set(xlabel='Crossing width',ylabel='Median oracle time (ms)',xticks=s.index)
r=v.query('b==1').groupby('n');k=np.arange(len(r));sol=[sum(y.lower==y.upper) for x,y in r]
b.bar(k,sol,color=green,width=.65);b.set(xticks=k,xticklabels=[str(x) for x,y in r],xlabel='Number of tasks',ylabel='Closed gaps out of five',ylim=(0,5.25))
for i,j in enumerate(sol):b.text(i,j-.6 if j else .12,str(j),ha='center',color='white' if j else '#122d43')
save(f,4)
f,a,b=make('A   Rounding each task upward','B   Duration shocks')
v=pd.read_csv('resolution.csv',index_col=0)
a.bar(range(5),(v>0).sum(),color=blue,label='Strict gain')
a.bar(range(5),((v>0).mul(v['60']>0,axis=0)).sum(),color='#e59444',label='Also at 60 s')
a.set(xticks=range(5),xticklabels=v.columns,xlabel='Rounding interval (seconds)',ylabel='Count out of 39,360',ylim=(0,1650));a.legend(ncol=2,fontsize=8,loc='upper center')
t=pd.read_csv('shocks.csv')
for col,k,mark,lab in [('known',blue,'o','Durations revealed'),('locked',orange,'s','Plan fixed')]:
 v=(t[col+'N']-t[col+'W']).groupby(t.cv).mean()
 b.plot(v.index,v.values,color=k,marker=mark,label=lab)
b.axhline(0,color='k',lw=.8);b.set(xticks=v.index,xlabel='Multiplier CV (%)',ylabel='Mean gain (orders)',ylim=(-.09,.18))
b.legend(loc='center right',fontsize=8)
save(f,5)
