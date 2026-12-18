"""Small independent check by enumerating every common path and all response orders."""
from itertools import product, permutations, combinations
import numpy as np
from inputs import line
from io import StringIO
import subprocess,pandas as pd
def plans(p,T):
 for order in permutations(range(3)):
  for waits in product(range(T+1),repeat=3):
   # Stop enumeration at the first launch at or beyond T.
   tail=False;t=0;z=[]
   for j,w in zip(order,waits):
    if tail and w:break
    t+=w;tail=t>=T;z.append((j,t));t+=p[j]
   else:yield z,not any(waits)
rows=[];expected=[];tested=0
for p in product([1,2,3],repeat=3):
 T=sum(p);paths=list(plans(p,T));tested+=len(paths);direct=[j for j,(_,b) in enumerate(paths) if b]
 for E,w in [([{0},{1},{2}],[1,2,4]),([{0,1},{1,2},{2}],[3,2,1]),([{0},{1,2}],[1,2])]:
  def reward(done):return sum(v for e,v in zip(E,w) if e<=done)
  from functools import lru_cache
  @lru_cache(None)
  def score(x,t,d):
   ans=reward(set(x))
   for order in permutations(set(range(3))-set(x)):
    b=t;done=set(x)
    for j in order:
     b+=p[j]
     if b>d:break
     done.add(j)
    ans=max(ans,reward(done))
   return ans
  ds=list(range(1,T+1))
  for h in range(T+1):
   vals=np.empty((T,len(paths)),int)
   for d in ds:
    sig=max(0,d-h);f=score((),0,d)
    for i,(path,_) in enumerate(paths):
     t=sig;x=[]
     for j,s in path:
      if s>=sig:break
      t=max(sig,s+p[j])
      if s+p[j]<=d:x.append(j)
     vals[d-1,i]=f-score(tuple(x),t,d)
   for m in (2,3):
    for D in combinations(ds,m):
     a=vals[np.array(D)-1].max(axis=0)
     rows.append(line(str(len(rows)),p,E,w,D,h,1));expected.append((a[direct].min(),a.min()))
z=pd.read_csv(StringIO(subprocess.check_output(['./solve'],input='\n'.join(rows),text=True)))
assert np.array_equal(expected,z[['N','W']].values)
print('All',len(z),'paired optima matched exhaustive paths with free response enumeration;',sum(z.N>z.W),'strict gains.')
