import pandas as pd, hashlib, pathlib, urllib.request,zipfile
p=pathlib.Path('uci.zip')
if not p.exists(): urllib.request.urlretrieve('https://archive.ics.uci.edu/static/public/352/online+retail.zip',p)
assert hashlib.sha256(p.read_bytes()).hexdigest()=='f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b'
with zipfile.ZipFile(p) as z, z.open('Online Retail.xlsx') as x:
 d=pd.read_excel(x,dtype={'InvoiceNo':str,'StockCode':str})
d=d[d.InvoiceNo.str.fullmatch('[0-9]+') & d.StockCode.str.fullmatch('[0-9]{5}[a-zA-Z]*') & (d.Quantity>0)& (d.UnitPrice>0)].drop_duplicates(['InvoiceNo','StockCode']).copy()
d['week']=(d.InvoiceDate-pd.Timestamp('2010-12-01')).dt.days//7
print(len(d),d.InvoiceNo.nunique(),d.week.max())
with open('retail.txt','w') as f:
 for i in range(4,53):
  t=d[d.week==i].copy()
  top=d[d.week.between(i-4,i-1)].groupby('StockCode').size().sort_values(ascending=False,kind='stable').index[:20]
  t['bit']=t.StockCode.map({s:1<<j for j,s in enumerate(top)})
  b=t.groupby('InvoiceNo').bit.sum().astype(int)
  b=b[b>0]
  print(i,len(b),*b,file=f)
