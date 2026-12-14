"""Reproduce the descriptive comparisons, interval estimates and cost examples."""
import pandas as pd,numpy as np
rng=np.random.default_rng(20261214)
rows=[]
for name,block in [('daily',7),('retail',5)]:
 df=pd.concat([pd.read_csv('../'+name+'_'+k+'.csv') for k in ['notice','matched']])
 a,b=[df[df['mode']==m].sort_values('id').set_index('id') for m in (1,5)]
 assert a.index.equals(b.index)
 for length in (block,block*2):
  n=len(a)
  ids=((rng.integers(n,size=(10000,(n+length-1)//length,1))+np.arange(length))%n).reshape(10000,-1)[:,:n]
  for col in ['minimax','h0','hB1','hB2','covered']:
   def values(x):return (x.hB1<=2).to_numpy(dtype=float) if col=='covered' else x[col].to_numpy()
   y=values(a)-values(b)
   lo,hi=np.quantile(y[ids].mean(axis=1),[.025,.975])
   rows.append([name,length,col,y.mean(),lo,hi])
 print(name,'strict crossing',((a.h0>b.h0)&(a.hB1<b.hB1)).sum())
 if name=='daily':
  pairs=[(0,a.h0.max()),(1,a.hB1.max()),(2,a.hB2.max()),(a.buffer.max(),0)]
  print('contracts',pairs)
  for cost in [0.5,4,18]:print('extra tick price',cost,'costs',[cost*i+j for i,j in pairs])
intervals=pd.DataFrame(rows,columns=['sample','block','contrast','estimate','low','high'])
intervals.to_csv('blocks.csv',index=False)
print(intervals.round(3).to_string(index=False))
p=pd.read_csv('portfolio.csv')
a=p.query('n>=8 & mode==1 & h==10').set_index('id')
s=pd.read_csv('stress.csv')
assert len(s)==36360
for col,v in [('upper','notice10'),('delay5','notice5'),('delay10','notice0')]:
 assert a[col].equals(s[s.rep==0].set_index('id')[v])
assert (s.notice10<=s.notice5).all() and (s.notice5<=s.notice0).all()
print(s.groupby(s.rep>0)[['notice10','notice5','notice0']].mean())
print('late increases',sum(a.delay5>a.upper))
print('above 24',p[p.n>24].groupby(['mode','h'])[['frequency','density','greedy','upper8','upper32','upper_rev','lower','upper']].mean().round(3).to_string())
print('large closed',p.query('n>24').eval('lower==upper').sum())
print('upper tails',p.query('n>24 & mode==1 & h==10').upper.quantile([.50,.90,.95,1]))
print('by regime')
for mode in (0,1):
 for h in (0,10):
  x=p[(p['mode']==mode)&(p.h==h)&(p.n>24)]
  print(mode,h,x['upper'].sum(),x.lower.sum(),sum(x.lower==x.upper),x.search_ms.median(),x.search_ms.max())
print('cohort checks')
c=pd.read_csv('cohorts.csv')
print(c.groupby(pd.cut(c.n,[0,7,20,24,130]),observed=True).agg({'n':'size','orders':'sum','split':'sum','paired':'sum','linked':'sum'}))
print('paired nontrivial',len(c[(c.paired==1)&(c.n>1)]))
w=pd.read_csv('windows.csv')
assert len(w)==3072 and np.array_equal(w.full,p.upper)
print(w[w.n>24].groupby(['mode','h'])[['full','half','quarter','final15']].mean())
s[s.rep>0].groupby(['id','n']).mean().drop(columns='rep').to_csv('stress_means.csv')
assert (a.delay5==a.delay10).all()
assert (s.notice5==s.notice0).all()
