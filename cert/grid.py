import csv
from study import waves
for table in ['small','jitter']:
 for k,x in enumerate(csv.DictReader(open('output/'+table+'.csv'))):
  if x['gain']=='0' and k%100:continue
  i,m,h,step,off=map(int,[x[t] for t in ['id','mode','h','step','phase']])
  _,_,n,o,*a=map(int,waves[i,m].split());T=sum(a[:n]);d=range(off,T+1,step)
  if table=='jitter':d=sorted({t+b for t in d for b in (-1,0,1) if 1<=t+b<=T})
  print(n,o,h,len(d),x['N'],x['I'],x['W'],*d,*a)
