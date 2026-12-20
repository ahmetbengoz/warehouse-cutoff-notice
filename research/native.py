from milp import *
def panel():
 for name,p,E,w,c in sukp():
  if int(name[4:6]) not in [2,17,6,21,9,24]:continue
  start=timed();a=Model();x=[a.var() for _ in p];y=[a.var(-v) for v in w];a.row(list(zip(x,p)),hi=c)
  for s,i in zip(E,y):
   for j in s:a.row([(i,1),(x[j],-1)])
  result=a.run(60)
  feasible=set() if result.x is None else {j for j in range(len(p)) if result.x[j]>.5}
  assert sum(p[j] for j in feasible)<=c
  val=sum(v for s,v in zip(E,w) if s<=feasible)
  yield dict(name=name,n=len(p),m=len(E),C=c,status=result.status,elapsed=timed()-start,value=val,upper=None if result.mip_dual_bound is None else -result.mip_dual_bound,chosen=' '.join(map(str,sorted(feasible))))

write("native.csv",panel())
