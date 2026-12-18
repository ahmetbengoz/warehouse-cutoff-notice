"""Independent time-indexed MILP and full-size single-budget SUKP controls."""
import numpy as np,time,resource,csv,warnings,sys
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy.sparse import coo_array
from inputs import sukp
warnings.filterwarnings('ignore',message='Unrecognized options detected')
def timed():return time.perf_counter()
class Model:
 def __init__(self):
  self.c=[];self.ub=[];self.lo=[];self.hi=[];self.I=[];self.J=[];self.V=[]
 def var(self,c=0,u=1):
  self.c.append(c);self.ub.append(u);return len(self.c)-1
 def row(self,z,lo=-np.inf,hi=0):
  for j,v in z:self.I.append(len(self.hi));self.J.append(j);self.V.append(v)
  self.lo.append(lo);self.hi.append(hi)
 def run(self,limit):
  M=coo_array((self.V,(self.I,self.J)),shape=(len(self.hi),len(self.c))).tocsc()
  return milp(self.c,integrality=1,bounds=Bounds(0,self.ub),constraints=LinearConstraint(M,self.lo,self.hi),options=dict(time_limit=limit,mip_rel_gap=0,threads=1))
def write(file,rows):
 with open(file,'w') as f:
  for i,r in enumerate(rows):
   if not i:w=csv.DictWriter(f,fieldnames=list(r));w.writeheader()
   w.writerow(r);f.flush()
def scenario(name='mil.in'):
 for line in open(name):
  key,*inp=line.split();it=iter(map(int,inp));kind,n,m,k,h=[next(it) for _ in range(5)]
  p=[next(it) for j in range(n)];D=[next(it) for j in range(k)]
  orders=[(next(it),next(it)) for j in range(m)]
  t0=timed()
  values=[(sum(p[j] for j in range(n) if s>>j&1),sum(w for a,w in orders if a&s==a)) for s in range(1<<n)]
  F=[max(v for t,v in values if t<=d) for d in D]
  oracle=timed()-t0
  for wait in [0,1]:
   start=timed();a=Model();r=a.var(1,sum(w for _,w in orders))
   for d,fd in reversed(list(zip(D,F))):
    x=[[a.var() for t in range(d)] for j in range(n)]
    if d==D[-1]:last=x
    for j in range(n):
     a.row([(v,1) for v in x[j]],hi=1)
     if d!=D[-1]:
      for t in range(d-h):a.row([(x[j][t],1),(last[j][t],-1)],0,0)
    for t in range(d):
     a.row([(x[j][u],1) for j in range(n) for u in range(max(0,t-p[j]+1),t+1)],0 if wait else 1,1)
    target=[(r,-1)]
    for mask,w in orders:
     y=a.var();target.append((y,-w))
     for j in range(n):
      if mask>>j&1:a.row([(y,1)]+[(x[j][u],-1) for u in range(d-p[j]+1)])
    a.row(target,hi=-fd)
   res=a.run(10)
   yield dict(key=key,n=n,k=k,wait=wait,oracle=oracle,elapsed=timed()-start,status=res.status,loss=res.fun,lb=res.mip_dual_bound,gap=res.mip_gap,nodes=res.mip_node_count,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
def parent():
 for name,p,E,w,c in sukp():
  start=timed();a=Model();x=[a.var() for _ in p];y=[a.var(-v) for v in w];a.row(list(zip(x,p)),hi=c)
  for s,i in zip(E,y):
   for j in s:a.row([(i,1),(x[j],-1)])
  result=a.run(5)
  feasible=set() if result.x is None else {j for j in range(len(p)) if result.x[j]>.5}
  assert sum(p[j] for j in feasible)<=c
  val=sum(v for s,v in zip(E,w) if s<=feasible)
  yield dict(name=name,n=len(p),m=len(E),C=c,status=result.status,elapsed=timed()-start,value=val,upper=None if result.mip_dual_bound is None else -result.mip_dual_bound,chosen=' '.join(map(str,sorted(feasible))))
if __name__=='__main__':
 name=sys.argv[1];write(name+'.csv',parent() if name=='parent' else scenario())
