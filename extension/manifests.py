"""Build wave incidence from the original CSV exports. No notebook is executed."""
from pathlib import Path
import ast,zipfile,hashlib,urllib.request,io
import pandas as pd,numpy as np
p=Path('foot.zip')
if not p.exists():
 urllib.request.urlretrieve('https://data.mendeley.com/public-api/zip/pf2w725pw3/download/1',p)
z=zipfile.ZipFile(p)
def load(name,sha,sep=';'):
 raw=z.read(next(x for x in z.namelist() if x.endswith('/'+name+'.csv')))
 assert hashlib.sha256(raw).hexdigest()==sha
 return pd.read_csv(io.BytesIO(raw),sep=sep)
a=load('Customer_Order','e28ae8ac9b368b9496b153fafb5af685bd94ba1530ffcb308dfcd5403601f325')
b=load('Picking_Wave','4065a8a94f68c402ef4543245373ac91f6835ecdf34a1e4674cb6981b394b88c')
c=load('Storage_Location','2895d9da16b4d63e85a17bfe050cc77b72d5654298072d6fa3b1732b1c1d6cc3',',')
d=load('Support_Points_Navigation','848dd2bafd5cce8506555e5fc83369eb985cb446edd84d3fa259f19be449c479')
a=a[a['quantity (units)']>0].copy()
a['date']=pd.to_datetime(a.creationDate,format='%d/%m/%Y %H:%M')
assert a.groupby('orderNumber').date.nunique().max()==a.groupby('waveNumber').date.nunique().max()==1
q=a.groupby('waveNumber')['quantity (units)'].sum()
lines=a.drop_duplicates(['waveNumber','Reference','Size (US)']).groupby('waveNumber').size()
coords=dict(zip(c.originalLocation,zip(c.x,c.y)))
coords.update({r.labels:ast.literal_eval(r.points_specified)[:2] for r in d.itertuples()})
depot=coords['CC-01']
def distance(u,v):return abs(u[0]-v[0])+abs(u[1]-v[1])
dist={}
for wave,g in b.groupby('waveNumber'):
 pts=[coords.get(k) for k in g.locations.str.strip()]
 if None in pts or g['quantityToPick (units)'].sum()!=q.get(wave):continue
 pts=[depot]+pts+[depot]
 dist[wave]=sum(distance(u,v) for u,v in zip(pts,pts[1:]))
med=np.median(list(dist.values()))
# Literature-based handling scenario. Travel is relative, scaled to a two-minute median.
base=180+15*lines+1.5*q
print('positive rows, orders, waves, linked waves, median coordinate distance',len(a),a.orderNumber.nunique(),len(q),len(dist),med)
# Fill unmatched waves by leave-cohort-out medians in five-SKU bands.
linked=pd.DataFrame({'distance':pd.Series(dist),'band':(lines-1)//5,'date':a.groupby('waveNumber').date.first()}).dropna()
audit=[]
sensitivity=open("variants.txt","w")
with open('waves.txt','w') as f:
 for i,(date,g) in enumerate(a.groupby('date')):
  jobs=sorted(g.waveNumber.unique()); ids={v:j for j,v in enumerate(jobs)}
  orders=[sorted({ids[x] for x in s}) for _,s in g.groupby('orderNumber').waveNumber]
  paired=all(x in dist for x in jobs)
  audit.append([i,len(jobs),len(orders),sum(len(s)>1 for s in orders),int(paired),g.operator.nunique(),sum(x in dist for x in jobs)])
  train=linked[linked.date!=date]
  typical=train.groupby('band').distance.median().to_dict()
  fallback=train.distance.median()
  route={x:dist.get(x,typical.get((lines[x]-1)//5,fallback)) for x in jobs}
  if len(jobs)>24:
   for variant,(l,u,v) in enumerate([(15,1.5,120),(10,1,120),(20,2,120),(15,1.5,60),(15,1.5,240)]):
    times=[int(np.ceil((180+l*lines[x]+u*q[x]+v*route[x]/med)/60)) for x in jobs]
    print(i,variant,len(jobs),len(orders),*times,*(v for s in orders for v in [len(s),*s]),file=sensitivity)
  for mode in [0,1]:
   times=[int(np.ceil((base[x]+(120*route[x]/med if mode else 0))/60)) for x in jobs]
   print(i,mode,len(jobs),len(orders),*times,*(v for s in orders for v in [len(s),*s]),file=f)
r=pd.DataFrame(audit,columns=['id','n','orders','split','paired','operators','linked'])
print(r.sum());print(r.groupby('paired').n.describe())
r.to_csv('cohorts.csv',index=False)
sensitivity.close()
