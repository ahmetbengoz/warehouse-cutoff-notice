"""Reproduce the v2.3.1 decision figures. Default checks the compact publication data.
Use --audit on the archived S2 result CSVs, --local for fresh machine-dependent runs."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
import sys
import json
plt.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'ps.fonttype':42,'pdf.fonttype':42})
ink='#112f43';teal='#006c72';orange='#ae421d';gray='#455364';light='#e8f1f3';rule='#c8d7dc'
def data():
    x=pd.read_csv('equal23.csv')
    y=pd.read_csv('second23.csv')
    assert x[y.columns].equals(y) and len(x)==94464
    out={}
    for radius,z in x[x.key.str.startswith('A')].groupby('rad'):
        assert len(z)==39360
        old=z.N>z.W
        win=z.cN>z.cW
        assert (z.cW>=z.W).all() and (z.cN>=z.N).all()
        counts=[int((win&t).sum()) for t in (old&(z.cW==z.W),old&(z.cW>z.W)&(z.cW<z.N),old&(z.cW>=z.N),~old)]
        assert sum(counts)==win.sum() and sum(counts[:2])==(z.cW<z.N).sum()
        out['radius'+str(radius)]=counts
    for name in ('bench23','hard23'):
        rows=pd.read_csv(name+'.csv').query('budget==3')
        assert len(rows)==100 and rows.key.nunique()==100
        out[name]=[]
        for n,b in rows.groupby('n'):
            assert len(b)==20
            out[name].append([int(n),int((b.lb==b.ub).sum()),int((b.lo==b.hi).sum())])
    s=pd.read_csv('screen.csv').groupby(['arm','rep'])['all'].sum().groupby('arm').median()
    out['seconds']=list(s.round(2))
    return out
ref=Path('reference/figure_values.json')
if '--audit' in sys.argv:
    assert data()==json.loads(ref.read_text())
frozen=data() if '--local' in sys.argv else json.loads(ref.read_text())
def finish(fig,i):
    for suffix in ('png','eps'):
        fig.savefig('Final'+str(i)+'.'+suffix,dpi=480,bbox_inches='tight',pad_inches=.05,facecolor='white')
    plt.close(fig)
def label(ax,x,y,t,sz=9,col=ink,bold=False,ha='left'):
    ax.text(x,y,t,ha=ha,va='center',color=col,fontsize=sz,weight='bold' if bold else 'normal',linespacing=1.19)
fig,(a,b)=plt.subplots(1,2,figsize=(7.1,2.77),gridspec_kw={'width_ratios':[1.35,1]},layout='constrained')
u=np.array(frozen['bench23']);v=np.array(frozen['hard23'])
for ax,t in ((a,'A   Solved at each size'),(b,'B   Time for 39,360 pairs')):
    ax.set_title(t,fontsize=10,color=ink,weight='bold',loc='left',pad=8)
    ax.grid(axis='y',color=rule,lw=.6)
    ax.set_axisbelow(True)
    ax.tick_params(length=2,color=gray,labelcolor=ink)
    for k in ['bottom','left']:ax.spines[k].set_color(rule)
a.set(xlim=(-.48,4.48),ylim=(0,22),xticks=range(5),xticklabels=u[:,0],yticks=range(0,21,5),ylabel='Optima proved out of 20',xlabel='Tasks')
assert (u[:,0]==v[:,0]).all()
series=[(u[:,1],'Subset, both',ink,'s','-')] if (u[:,1]==v[:,1]).all() else [(u[:,1],'Subset, 4',ink,'s','-'),(v[:,1],'Subset, 8',gray,'x','--')]
series.extend([(u[:,2],'MILP, 4 dates',teal,'o','--'),(v[:,2],'MILP, 8 dates',orange,'^',':')])
for vals,name,color,marker,ls in series:
    a.plot(range(5),vals,color=color,label=name,marker=marker,lw=1.7,ls=ls,ms=5)
a.legend(loc='lower left',frameon=False,fontsize=8.5,handlelength=2,borderaxespad=.25)
for j,vals,col in ((0,u[:,2],teal),(1,v[:,2],orange)):
    label(a,4.2,vals[-1],str(vals[-1]),8.5,col,True)
b.set(xticks=range(3),xticklabels=['None','Basic','Basic + q'],ylim=(0,12.7),yticks=[0,3,6,9,12],ylabel='Median total (seconds)',xlabel='Screening tests')
b.bar(range(3),frozen['seconds'],width=.58,color=[ink,teal,orange])
for i,x in enumerate(frozen['seconds']):label(b,i,x+.62,f'{x:.2f}',9,ink,True,'center')
finish(fig,3)
def board(height):
    fig,ax=plt.subplots(figsize=(7.1,height))
    fig.subplots_adjust(left=0,right=1,top=1,bottom=0)
    ax.set(xlim=(0,100),ylim=(0,100))
    ax.set_axis_off()
    return fig,ax
fig,a=board(2.57)
label(a,0,94,'Where does waiting improve nominal service at the same wider limit?',10,ink,True)
label(a,0,78,'Original comparison',9,gray,True)
for x,t in [(50,'±1 minute'),(77,'±2 minutes')]:
    label(a,x+10,78,t,9,gray,True,'center')
labels=['Full advantage retained','Partial advantage retained','Original gain lost, still ahead','Previously tied']
colors=[teal,teal,orange,ink]
a.plot([0,100],[71,71],lw=.8,color=rule)
for i,(t,c) in enumerate(zip(labels,colors)):
    y=62-i*13
    label(a,0,y,t,9,ink)
    for x,k in [(49,'radius1'),(76,'radius2')]:
        v=frozen[k][i]
        a.add_patch(Rectangle((x,y-3),16,6,color=light,lw=0))
        a.add_patch(Rectangle((x,y-3),16*v/250,6,color=c,lw=0))
        label(a,x+23,y,str(v),9.5,c,True,'right')
a.plot([0,100],[14,14],lw=.8,color=rule)
label(a,0,6,'Total gains out of 39,360',9.5,ink,True)
for x,k in [(49,'radius1'),(76,'radius2')]:label(a,x+23,6,str(sum(frozen[k])),10,ink,True,'right')
finish(fig,4)
fig,a=board(2.4)
for x,t in [(0,'What is fixed?'),(31,'What may change?'),(66,'What to compare')]:label(a,x,94,t,9.5,ink,True)
for j,(left,middle,right) in enumerate([
('Existing schedule','Keep the timed path.\nRespond to each signal.','Worst loss on the\nwider calendar'),
('Nominal service','Redesign each policy at\nthe same nominal cap.','Minimum wider loss\nunder that cap  (13)'),
('Wider service','Both must meet the\nwider dispatch optimum.','Minimum nominal loss\nunder that limit  (14)')]):
    y=72-j*28
    a.add_patch(Rectangle((0,y-12),25.5,24,color=[gray,teal,ink][j],lw=0))
    label(a,12.75,y,left,9,'white',True,'center')
    label(a,30.7,y,middle,8.9)
    a.add_patch(Rectangle((65,y-12),35,24,color=light,lw=0))
    label(a,67,y,right,9.1)
    for l,r in [(25.8,30.5),(60,64.7)]:
        a.add_patch(FancyArrowPatch((l,y),(r,y),arrowstyle='-|>',mutation_scale=10,color=gray,lw=1))
finish(fig,5)
