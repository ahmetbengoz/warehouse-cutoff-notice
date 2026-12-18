import pandas as pd,subprocess
from io import StringIO
from inputs import *
a=pd.read_csv('warehouse.csv');a=a[a.key.str[0]=='A']
s=dict(zip(a.key,a.W));win=set(a[a.N>a.W].key)
rows=[]
for row in open('warehouse.in'):
 k=row.split()[0]
 if k in win:rows.append(str(s[k])+' '+row)
b=pd.read_csv(StringIO(subprocess.check_output(['./pauses'],input=''.join(rows),text=True)))
old=pd.read_csv('../cert/output/small.csv')
old['key']=['A%d_%d_%d_%d_%d'%(x.id,x.mode,x.step,x.phase,x.h) for x in old.itertuples()]
v=old.merge(b,how='left').fillna(0)
assert ((v.kstar>0)==(v.I>v.W)).all()
v.to_csv('pauses.csv',index=False)
print(v.kstar.value_counts())
