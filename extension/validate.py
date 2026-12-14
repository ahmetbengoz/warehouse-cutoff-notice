import pandas as pd,numpy as np
x=pd.read_csv('raw_exact.csv')
p=pd.read_csv('portfolio.csv')
assert len(p)==3072 and len(x)==1326
with open('oracle_check.txt') as f:
 n=0
 lookup={(r.id,r.mode):r.oracle.strip() for r in x.itertuples()}
 for line in f:
  i,k,s=line.strip().split(' ',2)
  if (int(i),int(k)) in lookup:
   assert lookup[int(i),int(k)]==s
   n+=1
assert n==len(x)
x=x.drop(columns='oracle')
x.to_csv('exact_results.csv',index=False)
d=p.merge(x,how='left',on=['id','mode','n'])
d['optimal']=np.where(d.h==0,d.fixed,d.adaptive)
d.loc[d.optimal<0,'optimal']=np.nan
a=d.dropna(subset=['optimal'])
assert ((a.lower<=a.optimal)&(a.upper>=a.optimal)).all()
print(len(a),'exact objectives within certificates;',n,'oracle curves matched')
d['width']=d.upper-d.lower
d['closed']=d.width==0
d['gap']=d.upper-d.optimal
d['optimal_hit']=(d.upper==d.optimal).where(d.optimal.notna())
d['size']=pd.cut(d.n,[0,1,7,15,20,24,64,130])
def report(y,keys):
 print(y.groupby(keys,observed=True)[['frequency','density','greedy','upper32','upper','lower','closed','optimal','gap','optimal_hit','search_ms']].mean().round(3).to_string())
report(d,['size','h'])
report(d[d.n>=8],['mode','h'])
print('over 24');print(d[d.n>24].groupby(['mode','h']).agg({'width':['mean','max'],'closed':'sum','upper':'mean','n':'size'}))
print(d.groupby('size',observed=True)[['fixed_s','recourse_s','search_ms','oracle_ms']].median())
