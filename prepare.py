import pandas as pd, numpy as np, hashlib, pathlib, urllib.request
p=pathlib.Path('orders.csv')
if not p.exists(): urllib.request.urlretrieve('https://zenodo.org/records/14211836/files/orders.csv',p)
assert hashlib.md5(p.read_bytes()).hexdigest()=='d7ba093c3d4220e0218264e600b7d52e'
d=pd.read_csv(p)
assert d.Address.str.match(r'^01A(0[1-9]|1[0-9]|20)').all()
d['bit']=1 << (d.Address.str[3:5].astype(int).values-1)
g=d.groupby('Order_Num')
o=g.agg(day=('Date','max'),start=('Date','min'),lines=('bit','size'))
o['basket']=d.drop_duplicates(['Order_Num','bit']).groupby('Order_Num').bit.sum()
print(len(d),len(o),sum(o.day!=o.start),o.lines.describe(),o.basket.map(lambda x:int(x).bit_count()).describe())
with open('cases.txt','w') as f:
 for i,(day,a) in enumerate(o.groupby('day')):
  print(i,len(a),*a.basket,file=f)

with open('single.txt','w') as f:
 for i,(day,a) in enumerate(o[o.start==o.day].groupby('day')):
  print(i,len(a),*a.basket,file=f)
