import pandas as pd
a=pd.read_csv('parallel.csv').merge(pd.read_csv('cohorts.csv'))
x,y=[b.set_index('id') for _,b in a.groupby('crews')]
z=pd.read_csv('exact_results.csv').query('mode==1').set_index('id').loc[x.index]
assert (x.fixed==z.fixed).all() and (x.notice==z.adaptive).all() and x.index.equals(y.index)
print('Serial enumeration checks',len(x))
for b in (x,y):
 b['gain']=b.fixed-b.notice
 assert b.full.eq(0).all() and b.gain.ge(0).all()
 print(b.query('operators>1')[['fixed','notice','gain']].agg(['size','sum','mean']))
print('gain with two vs one', (y.gain-x.gain)[x.operators>1].apply(lambda v:(v>0)-(v<0)).value_counts())
r=pd.read_csv('robustness.csv')
assert len(r)==1050 and not r.duplicated(['id','variant','h']).any()
p=pd.read_csv('portfolio.csv').query('mode==1 and n>24')
assert len(p.merge(r.query('variant==0'),on=['id','h','lower','upper']))==210
for v,g in r.groupby('variant'):
 x,y=[b.set_index('id') for _,b in g.groupby('h')]
 assert x.index.equals(y.index) and len(x)==105
 u=y.upper.clip(upper=x.replay10)
 lo=(x.lower-u).clip(lower=0);hi=x.upper-y.lower
 assert (hi>=lo).all() and (x.upper>=x.replay10).all() and (y.lower<=u).all()
 print('variant fixed replay adaptive pooled lower upper positive zero',v,x.upper.sum(),x.replay10.sum(),y.upper.sum(),u.sum(),lo.sum(),hi.sum(),(lo>0).sum(),(hi==0).sum())
 if v==0:
  for b in (x,y):
   print(b[['width8','width32','rank32']].sum(),(b.width8!=b.width32).sum(),(b.rank32!=b.width32).sum())
  print('base lower', (x.lower-y.upper).clip(lower=0).sum(),(x.lower>y.upper).sum(),'paired replay improvements', (x.upper>x.replay10).sum(),(x.replay10>y.upper).sum(),(x.replay10<y.upper).sum())
