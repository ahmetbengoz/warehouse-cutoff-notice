import pandas as pd
a=pd.read_csv('crews.csv')
assert len(a)==341*3 and not a.duplicated(['id','rule']).any()
assert (a.fixed>=a.notice).all() and (a.notice>=0).all()
s=a.query('n<=8').merge(pd.read_csv('parallel.csv').query('crews==2'),on=['id','n'],suffixes=('','_opt'))
assert len(s)==236*3 and (s.fixed>=s.fixed_opt).all() and (s.notice>=s.notice_opt).all()
print('Exhaustive informed curve deadlines incl zero, prefix checks',s.horizon.add(1).sum()//3,s.horizon.add(1).sum())
b=a.query('n>=25').copy()
b['gain']=b.fixed-b.notice
print(b.groupby('rule')[['fixed','notice','gain']].sum())
print('strict reductions by rule',b.query('gain>0').groupby('rule').size())
f=b.loc[b.groupby('id').fixed.idxmin()]
print('best fixed, same list replay, best adaptive, strict fixed replay',f.fixed.sum(),f.notice.sum(),b.groupby('id').notice.min().sum(),(f.gain>0).sum())
print('cohorts improved on all, none',sum(b.groupby('id').gain.min()>0),sum(b.groupby('id').gain.max()==0))
d=pd.read_csv('directions.csv')
assert len(d)==840 and not d.duplicated(['id','h','width','alternate']).any()
p=pd.read_csv('portfolio.csv').query('mode==1 and n>=25')
d=d.merge(p,on=['id','h'])
assert len(d)==840
base=d.query('alternate==0 and width==32')
assert base.forward.eq(base.upper32).all() and base.backward.eq(base.upper_rev).all()
d['both']=d[['forward','backward']].min(axis=1)
d['combined']=d[['both','frequency','density','greedy']].min(axis=1)
assert d.both.ge(d.lower).all()
r=d.merge(pd.read_csv('robustness.csv').query('variant==0'),on=['id','h'],suffixes=('','_r'))
for w,k,col in [(8,0,'width8'),(32,0,'width32'),(32,1,'rank32')]:
 z=r[(r.width==w)&(r.alternate==k)]
 assert len(z)==210 and z.combined.eq(z[col]).all()
d['fwin']=d.forward<d.backward
d['bwin']=d.forward>d.backward
print(d.groupby(['h','width','alternate'])[['forward','backward','both','combined','fwin','bwin']].sum().to_string())
q=s.groupby('id')[['fixed','fixed_opt','notice','notice_opt']].min()
for col in ['fixed','notice']:
 gap=q[col]-q[col+'_opt']
 print('Small best-of-three gap (sum, maximum, exact count)',col,gap.sum(),gap.max(),gap.eq(0).sum())
print('Large horizons, evaluated deadlines',b.horizon.min(),b.horizon.max(),b.horizon.add(1).sum()//3)
