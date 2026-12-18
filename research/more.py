import pandas as pd,numpy as np
z=pd.read_csv('features.csv').set_index('key')
m=pd.read_csv('target.csv')
for i,c in enumerate('NW'):
 x=m[m.wait==i].set_index('key')
 opt=z.loc[x.index,c]
 assert len(x)==24 and (x[x.status==0].loss.round()==opt[x.status==0]).all()
 print(c,x.status.value_counts().to_dict(),x.elapsed.quantile([.50,.90,.95]).tolist(),x.rss.max(), x[x.status!=0])
 assert (opt<=x.loss.fillna(1e8)+1e-6).all() and (opt>=x.lb.fillna(0)-1e-6).all()
t=pd.read_csv('tie.csv').join(z,on='key',rsuffix='_old');assert len(t)==2940
for d,a in t.groupby('radius'):
 for c in 'NW':
  assert ((a['O'+c+str(d)]<=a['L'+c])&(a['L'+c]<=a['T'+c+str(d)])).all()
 print(d,(a.LN>a.LW).sum(),(a.LN<a.LW).sum(),(a.LN-a.LW).sum(),(a.LW>a['OW'+str(d)]).sum(),(a.LW>a['ON'+str(d)]).sum())
print(z.groupby('win')[['alignment','cv','n','hrel','jump','K','shared','width']].mean())
print(pd.read_csv('two.csv').agg({'n':['min','max'],'unions':'max','eligible':'max','saved':'sum'}))
from pathlib import Path
if Path('parent.csv').exists():print(pd.read_csv('parent.csv').status.value_counts())
