import pandas as pd,numpy as np,sys,hashlib
from pathlib import Path
cols={'cap22':'key radius policy cap nominal wide plan','screen':'key rep arm N W reason calls visits','trade':'key id rad win e N W C RN RW gapN gapW gapC rev vsN common','phases':'id n step phase wait lb ub','encoding':'group key mode width peak','cold':'key X truth visits calls F','stress':'key dist cv rep baseN baseW lockedN lockedW radius','dated':'key n d1 d2 eligible unions F1 F2 hn hw'}
rows=[]
for f,v in cols.items():
 x=pd.read_csv(f+'.csv',usecols=v.split())
 rows.append(f+' '+str(len(x))+' '+hashlib.sha256(x[v.split()].to_csv(index=False,lineterminator='\n').encode()).hexdigest())
s='\n'.join(rows)+'\n'
print(s)
if '--init' in sys.argv:Path('reference/hashes22.txt').write_text(s)
else:assert s==Path('reference/hashes22.txt').read_text()
m=pd.read_csv('panel.csv')
c=pd.read_csv('cold.csv')
p=c.merge(m,on=['key','X'])
assert len(p)==129 and (p.lo<=p.truth).all() and (p.hi>=p.truth).all()
M=c.pivot(index='key',columns='X',values='truth')
assert (M.N>=M.I).all() and (M.I>=M.W).all()
print('Panel zeros and strict gains',sum(M.N==0),sum(M.N>M.W),sum(M.I>M.W))
print(pd.read_csv('encoding.csv').groupby(['group','mode'])[['width','oracle','ordering','peak']].median())
print(pd.read_csv('dated.csv')[['special','subset']].median())
z=pd.read_csv('features.csv')
x=z[z.N>z.W]
print('Nominal one-order advantages',sum(x.N-x.W==1))
y=pd.read_csv('trade.csv')
print(y.query('rad==1 and e==0 and win').groupby('common').size())
print('screen T',z.key.shape)
print(pd.read_csv('screen.csv').groupby('arm').agg(tlow=('T','min'),thigh=('T','max')))
print('cases strict fixed',p.groupby(['X','status']).size())
