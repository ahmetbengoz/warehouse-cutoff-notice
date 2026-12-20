import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np,pandas as pd
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#71808a','text.color':'#122d43','axes.labelcolor':'#122d43','legend.frameon':False,'ps.fonttype':42,'pdf.fonttype':42})
blue='#115770';orange='#ad4019';green='#357450';ink='#122d43'
def save(f,n):
 for ext in ('eps','png'):f.savefig('Main'+str(n)+'.'+ext,dpi=480,bbox_inches='tight',pad_inches=.05)
 plt.close(f)
def make(t1,t2):
 f,(a,b)=plt.subplots(1,2,figsize=(7.1,2.85),layout='constrained')
 for ax,t in zip((a,b),(t1,t2)):
  ax.set_title(t,fontsize=10,loc='left',fontweight='bold',pad=10)
  ax.grid(axis='y',color='#d9e3eb',linewidth=.6);ax.set_axisbelow(True)
 return f,a,b
f,a=plt.subplots(figsize=(7,2.8),layout='constrained')
a.set(xlim=(-.05,7.05),ylim=(-.6,3.8),yticks=[0,1.3,2.6],yticklabels=['Added date 5','Late date 6','Early date 3'],xticks=range(8),xlabel='Time (ticks)')
a.spines['left'].set_visible(False);a.tick_params(axis='y',length=0)
for y,d,job,length,colour in [(2.6,3,'A',2,green),(1.3,6,'B',5,blue),(0,5,'B',5,blue)]:
 a.barh(y,1,.54,left=0,color='#dfe6ee');a.text(.5,y,'Wait',ha='center',va='center',fontsize=8)
 a.barh(y,length,.54,left=1,color=colour);a.text(1+length/2,y,job,ha='center',va='center',color='white',fontweight='bold')
 a.plot([d-2,d-2],[y+.29,y+.5],color=ink,marker='v',markevery=[0],ms=4)
 a.text(d-2,y+.55,'Signal',ha='center',fontsize=8)
 a.plot([d,d],[y-.4,y+.37],color=orange,lw=2)
 a.text(d+.09,y+.4,'Deadline',color=orange,fontsize=8)
 if y==0:a.barh(0,1,.54,left=5,facecolor='#f6e1d7',edgecolor=orange,hatch='///',lw=.8)
a.set_title('A two-tick warning on a machine that cannot interrupt a task',loc='left',fontsize=10,fontweight='bold')
save(f,1)
c=pd.read_csv('curves.csv');z=pd.read_csv('features.csv').query('h==5')
x=c[c.key=='A41_1_5_2_5']
f,a,b=make('A   A tight example','B   Positive warning savings')
for v,m,k,t in [('N','o',blue,'Immediate'),('W','s',orange,'Waiting allowed')]:
 a.plot(x.h,x[v],marker=m,color=k,drawstyle='steps-post',label=t,markersize=(6 if v=='N' else 3),lw=(2.6 if v=='N' else 1.3))
a.set(yticks=[0,1],xlabel='Warning (minutes)',ylabel='Worst shortfall (orders)',xticks=[0,2,4,6,8,10]);a.legend(loc='lower left',fontsize=8)
v=(z.hn-z.hw).value_counts()
b.bar(range(1,5),[v[i] for i in range(1,5)],color=blue,width=.66)
for i in range(1,5):b.text(i,v[i]+18,str(v[i]),ha='center')
b.set(xlabel='Minutes saved',ylabel='Number of calendars',ylim=(0,1050),xticks=[1,2,3,4])
save(f,2)
f,a,b=make('A   Time to a proven optimum','B   Screening all 39,360 pairs')
c=pd.read_csv('cold.csv');m=pd.read_csv('panel.csv')
for t,col,l,ls in [(c.oracle+c.search,blue,'Subset','-'),(m.total[m.gap==0],orange,'Scenario MILP','--')]:
 x=np.sort(t[t<=3]);a.step(np.r_[1e-6,x,3],np.r_[0,np.arange(1,len(x)+1),len(x)]/129*100,where='post',label=l,color=col,lw=1.8,ls=ls)
a.set(xscale='log',xlabel='Cold elapsed time (seconds)',ylabel='Solved (%)',ylim=(0,106),xlim=(1e-6,3.8),xticks=[1e-6,1e-4,1e-2,1])
a.legend(loc='upper left',fontsize=8)
s=pd.read_csv('screen.csv').groupby(['arm','rep'])['all'].sum().groupby('arm').median()
b.set(xticks=[0,1,2],xticklabels=['None','Basic','Basic + q'],ylabel='Median summed time (s)',xlabel='Elimination tests',ylim=(0,12.4))
b.bar([0,1,2],s,color=[blue,green,orange],width=.61)
for i,h in enumerate(s):b.text(i,h+.22,'%.2f'%h,ha='center')
save(f,3)
z=pd.read_csv('trade.csv').query('win')
f,a,b=make('A   Above the wider dispatch optimum','B   Remaining gap for waiting')
for rad,x in z.groupby('rad'):
 style=dict(color=blue if rad==1 else orange,marker='o' if rad==1 else 's',label='±%d min'%rad,ls='-' if rad==1 else '--',markersize=5)
 p=x.groupby('e')
 a.plot(p.vsN.sum(),**style);b.plot(p.gapW.mean(),**style)
 for i,h in enumerate(p.vsN.sum()):a.text(i,h+(27 if rad==2 else -50),str(h),ha='center',fontsize=8,color=style['color'])
for ax in [a,b]:ax.set(xlabel='Extra nominal loss allowed (orders)',xticks=range(4),xlim=(-.18,3.18))
a.set(ylabel='Cases out of 735',ylim=(0,752));b.set(ylabel='Mean excess loss (orders)',ylim=(0,5.6));b.legend()
save(f,4)
