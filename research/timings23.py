import pandas as pd
for name in ['bench23','hard23']:
 a=pd.read_csv(name+'.csv')
 assert (a[['lb','lo']].max(axis=1)<=a[['ub','hi']].min(axis=1)).all()
 a['cpp']=a.oracle+a.subprocess
 a['py']=a.oracle+a.assembly+a.milp
 for i,x in a.groupby('budget'):
  print(name,i,len(x),'closed',sum(x.lb==x.ub),sum(x.lo==x.hi),'in budget',sum((x.lb==x.ub)&(x.cpp<=i)),sum((x.lo==x.hi)&(x.py<=i)),'positive LB',sum(x.lb>0),'max gaps',(x.ub-x.lb).max(),(x.hi-x.lo).max())
  print((x[['oracle','subset','cpp','assembly','milp','py']].quantile([.5,.95])*1000).round(2))
  for j,y in x.groupby('n'):print(j,sum(y.lb==y.ub),sum(y.lo==y.hi))
