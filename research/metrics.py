"""Checked aggregate results and matched analyses. Run from research/."""
import pandas as pd,numpy as np
from sklearn.metrics import average_precision_score,balanced_accuracy_score,precision_score,recall_score
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import GroupKFold
from inputs import warehouse
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#71808a','text.color':'#122d43','axes.labelcolor':'#122d43'})
blue='#115770';orange='#ae421b';green='#327754'
def save(f,n):
 for ext in ('eps','png'):f.savefig('Figure_'+str(n)+'.'+ext,dpi=500,bbox_inches='tight',pad_inches=.05)
 plt.close(f)
def feature(p,E,w):
 n=len(p);deg=[sum(i in e for e in E) for i in range(n)]
 rew=np.array([sum(v for e,v in zip(E,w) if i in e) for i in range(n)])
 width=max(sum(min(e)<=i<max(e) for e in E) for i in range(n))
 return [np.std(p)/np.mean(p),np.median(p),sum(len(e)>1 for e in E)/max(len(E),1),width,np.mean(deg),max(deg),np.square(rew/max(1,sum(rew))).sum()]
cols='cv med shared width deg maxdeg hhi'.split()
def design(prefix):
 d={}
 for line in open(prefix+'.in'):
  key,*a=line.split();it=iter(map(int,a));kind,n,m,k,h=[next(it) for _ in range(5)]
  p=[next(it) for _ in range(n)];D=[next(it) for _ in range(k)]
  pairs=[(next(it),next(it)) for _ in range(m)]
  E=[{j for j in range(n) if x>>j&1} for x,_ in pairs]
  d[key]=feature(p,E,[v for x,v in pairs])
 return pd.DataFrame.from_dict(d,orient='index',columns=cols)
A=pd.read_csv('warehouse.csv');assert len(A)==196800
z=A[A.key.str.startswith('A')].copy()
z[['id','mode','step','phase','lead']]=z.key.str[1:].str.split('_',expand=True).astype(int).values
z['gain']=z.N-z.W;z['win']=z.gain>0;z['rate']=z.gain/z.B.replace(0,np.nan)
j=pd.read_csv('pauses.csv');assert len(j)==len(z)==39360
assert (j.set_index('key')[['N','W']].sort_index().values==z.set_index('key')[['N','W']].sort_index().values).all()
old=pd.read_csv('../cert/output/jitter.csv')
old['key']=['A%d_%d_%d_%d_%d'%(x.id,x.mode,x.step,x.phase,x.h) for x in old.itertuples()]
assert np.array_equal(old.set_index('key')[['N','W']].sort_index().values,z.set_index('key')[['ON1','OW1']].sort_index().values)
print('unit summaries',z.win.mean(),z.groupby(['id','mode','h','step']).win.mean().mean(),j.kstar.value_counts().to_dict())
print('screening',z.screen.value_counts().to_dict(),z.query('screen==0').win.sum())
print('reward',z[['B','U','gain']].mean(),(z.U<z.B).sum(),((z.U==0)&(z.B>0)).sum(),z[z.win][['B','U','gain']].mean())
base=z[z.h==5].copy()
def bound(d,label):
 v=d[d.g>0].copy()
 for suffix in ('','1'):
  gap=v['hn'+suffix]-v['hw'+suffix];eta=gap/v.g;q=v['q'+suffix]
  print(label,suffix,len(d),len(v),'positive,full,mean,median positive,p95+,q<g,q=0,gmean,qmean,tightQ',sum(gap>0),sum(gap==v.g),eta.mean(),eta[eta>0].median(),eta[eta>0].quantile(.95),sum(q<v.g),sum(q==0),v.g.mean(),q.mean(),sum((q>0)&(gap==q)))
bound(base,'wave')
print('savings', (base.hn-base.hw).value_counts().sort_index().to_dict())
print('by step',base[base.g>0].assign(saving=base.hn-base.hw).groupby('step').saving.agg(['size','mean','max',lambda x:(x>0).sum(),lambda x:(x==4).sum()]))
print('exact gap examples',base[(base.g>0)&(base.hn-base.hw==base.g)][['key','hn','hw']].head())
radii=[1,2,3,5];fixed=[]
for i in radii:
 n,w,l,r,en,ew=[z[x+str(i)] for x in ['TN','TW','ON','OW','EN','EW']]
 fixed.append([i,sum(l>r),sum(n>w),sum(n<w),sum((n>w)&z.win),sum(w>r),sum(w-r),sum(n-l),sum(n-w),np.mean(en-ew),sum((w>n)&z.win)])
print('radius, new wins, kept, worse, kept, TW>OW, excess W,excess N,gain sum,uniform,negative',fixed)
x=A[A.key.str.startswith('Q')].copy();x['key0']='A'+x.key.str[1:].str.rsplit('_',n=1).str[0];x['dt']=x.key.str.split('_').str[-1].astype(int)
x['gain']=x.N-x.W;X=x.pivot(index='key0',columns='dt',values='gain');X[60]=z.set_index('key').gain;assert not X.isna().any().any()
print('seconds dt,nwin,sum,overlap1,overlap60')
for dt,v in X.items():print(dt,sum(v>0),sum(v),sum((v>0)&(X[1]>0)),sum((v>0)&(X[60]>0)))
print('allfive',sum((X>0).all(axis=1)),sum((X>0).any(axis=1)))
X.to_csv('resolution.csv')
B=pd.read_csv('synth.csv').join(design('synth'),on='key')
B[['rep','top','calendar','rewards','size','fraction','nomcv']]=B.key.str.split('_',expand=True)
B['gain']=B.N-B.W;B['win']=B.gain>0
bound(B,'synth')
print(B.groupby('top').agg(wins=('win','sum'),gain=('gain','sum'),width=('width','mean'),time=('Wtime','median')))
print(B.groupby('nomcv').win.agg(['size','sum']))
print(B[B.n<=12].groupby('top')[['B','U','gain']].mean())
P=B.pivot(index='rep',columns='top',values='win')
for k in ['cluster','hub','random']:print(k,int((P[k]&~P.additive).sum()),int((~P[k]&P.additive).sum()))
B.to_csv('design.csv',index=False)
e=pd.read_csv('external.csv').join(design('external'),on='key')
for name,v in e.groupby(e.key.str[0]):
 bound(v,name);print(name,len(v),(v.N>v.W).sum(),(v.N-v.W).max(),v.width.describe().to_dict())
a=pd.read_csv('width.csv')
print(a.groupby('b').agg(med=('oracle_ms','median'),maxrss=('rss','max')))
print(a[a.n==32].groupby('b').oracle_ms.median())
print(a[a.b==1].assign(done=a.lower==a.upper,gap=a.upper-a.lower).groupby('n').agg(solved=('done','sum'),time=('search_ms','median'),maxgap=('gap','max'),calls=('calls','median')))
mip=pd.read_csv('mip.csv');m=pd.read_csv('mil.csv').set_index('key')
for w,c in enumerate('NW'):
 v=mip[mip.wait==w].set_index('key');assert len(v)==90 and v.status.eq(0).all() and (abs(v.loss-m[c])<1e-6).all()
 print(c,'MILP',v.elapsed.quantile([.5,.9,.95]).tolist(),v.rss.max(),v.oracle.median(),'cpp',m[c+'time'].quantile([.5,.9,.95]).tolist(),m.oracle.median(),m.rss.max())
print('positive mip',sum(m.N>m.W))
t=pd.read_csv('shocks.csv');assert len(t)==92664
t['adv']=t.lockedN-t.lockedW;t['known']=t.knownN-t.knownW
print(t.groupby(['dist','cv']).agg(N=('lockedN','mean'),W=('lockedW','mean'),adv=('adv','mean'),wins=('adv',lambda x:sum(x>0)),loss=('adv',lambda x:sum(x<0)),known=('known','mean')))
print('actual gain after shocks',t.groupby('cv')[['adv','known']].mean())
features={}
for i,m,p,E in warehouse():
 ar=np.arange(1<<len(p));t0=0*ar;score=0*ar
 for j,u in enumerate(p):t0+=((ar>>j)&1)*u
 for s in E:
  a=sum(1<<j for j in s);score+=(ar&a)==a
 F=np.zeros(sum(p)+1,int);np.maximum.at(F,t0,score);F=np.maximum.accumulate(F)
 for step in (5,10,15):
  for b in range(1,step+1):
   seq=F[b::step]
   features[i,m,step,b]=feature(p,E,[1]*len(E))+[np.diff(seq,prepend=0).max(),np.mean(seq>F[b-1:-1:step])]
z=z.join(pd.DataFrame(list(features.values()),index=pd.MultiIndex.from_tuples(list(features)),columns=cols+['jump','alignment']).rename_axis(['id','mode','step','phase']),on=['id','mode','step','phase'])
z['hrel']=z.h/z.med;z['grel']=z.g/z.med
params=['n','mode','K','hrel','grel','phase','jump','alignment']+cols
z['oof']=0.;z['fold']=-1
for k,(a,b) in enumerate(GroupKFold(n_splits=5).split(z,groups=z.id)):
 tr=z.iloc[a];test=z.iloc[b];assert not set(tr.id)&set(test.id)
 tree=DecisionTreeClassifier(max_depth=4,min_samples_leaf=100,random_state=708).fit(tr[params],tr.win)
 z.loc[test.index,'oof']=tree.predict_proba(test[params])[:,1];z.loc[test.index,'fold']=k
pred=z.oof>=.05
print('CV',average_precision_score(z.win,z.oof),precision_score(z.win,pred),recall_score(z.win,pred),balanced_accuracy_score(z.win,pred),sum(pred),sum(z.gain[~pred]))
z.to_csv('features.csv',index=False)
print('all checks passed')
