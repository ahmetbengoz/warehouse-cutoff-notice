import pandas as pd
a=pd.read_csv('equal23.csv')
s=pd.read_csv('second23.csv')
assert len(a)==94464 and a[s.columns].equals(s) and not a.duplicated(['key','rad']).any()
assert ((a.N>=a.I)&(a.I>=a.W)&(a.cN>=a.cW)&(a.cN>=a.N)&(a.cW>=a.W)&(a.wideN>=a.cN)&(a.wideN>=a.wideW)).all()
f=pd.read_csv('features.csv').set_index('key')
u=a[a.key.str.startswith('A')]
for i,x in u.groupby('rad'):
 z=f.loc[x.key]
 for c,b in zip(['N','W','wideN','wideW'],['N','W','ON'+str(i),'OW'+str(i)]):assert (x[c].values==z[b].values).all()
 v=pd.read_csv('inverse.csv').query('radius==@i').set_index('key')
 assert (x.set_index('key').loc[v.index].cW==v.leastNominal).all()
 for y in [x,x[x.N>x.W],x[x.N==x.W]]:
  d=y.cN-y.cW;g=(y.N-y.cW).clip(lower=0)
  print(i,len(y),'common',(d>0).sum(),d.sum(),'old',(g>0).sum(),g.sum(),'hidden',((d>0)&(g==0)).sum(),'N moves',(y.cN>y.N).sum(),'wide W gains',(y.wideW<y.wideN).sum())
 for prefix in ['','P5_','P20_']:
  y=a[a.rad==i].set_index('key').loc[prefix+z[z.step==z.phase].index]
  print(i,prefix,len(y),(y.N>y.W).sum(),(y.cN>y.cW).sum(),*[round(100*(k/y.total).mean(),5) for k in (y.N,y.I,y.W,y.N-y.W,y.cN-y.cW)])
c=pd.read_csv('curves.csv');m=c.key.map(u[u.rad==1].set_index('key').total)
t=[]
for name,r in [(str(i),m*0+i) for i in range(4)]+[(str(i/10)+'%',m*i//1000) for i in (10,25,50,100)]:
 H=[c[c[j]<=r].groupby('key').h.min() for j in ('N','W')]
 d=H[0]-H[1]
 assert len(d)==19680 and d.min()>=0 and not d.isna().any()
 if name=='0':base=d
 print(name,c[(c.h==0)&(r==0)].shape[0],(d>0).sum(),d.sum(),d.max(),((base==0)&(d>0)).sum())
 t.append(pd.DataFrame(dict(key=d.index,tolerance=name,r=r.groupby(c.key).first().values,HN=H[0].values,HW=H[1].values)))
pd.concat(t).to_csv('tolerance23.csv',index=False)
from collections import Counter
cnt=Counter()
for line in open('warehouse.in'):
 if line.startswith('Q'):
  k,_,n,m,K,h,*a=line.split(); n=int(n);K=int(K)
  if max(map(int,a[n:n+K]))>sum(map(int,a[:n])):cnt[k.split('_')[-1]]+=1
print(cnt)
b=pd.read_csv('../cert/output/small.csv')
b['key']='A'+b[['id','mode','step','phase','h']].astype(str).agg('_'.join,axis=1)
assert (u.query('rad==1').set_index('key').loc[b.key].I.values==b.I.values).all()
