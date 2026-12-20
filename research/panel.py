from milp import *
import subprocess, pandas as pd
from pathlib import Path
from scipy.optimize._highspy._core import _Highs
from two import two
def prepare():
 z=pd.read_csv('features.csv')
 q=z[((z.n>=7)&(z.n<=10))&(z.K<=8)].copy()
 q['tier']=np.where(q.N==0,0,np.where(q.N==q.W,1,2))
 ids=set(q.groupby('tier').sample(4,random_state=439).key)
 s=pd.read_csv('design.csv')
 ids.update(s.query('n>=12 and K<=10').groupby(['n','top']).sample(2,random_state=441).key)
 L=open('mil.in').readlines()[:9]+open('target.in').readlines()[:6]
 for name in ['warehouse','synth']:
  L.extend(l for l in open(name+'.in') if l.split()[0] in ids)
 assert len(L)==43
 Path('panel.in').write_text(''.join(L))
 with open('cold.csv','w') as f:subprocess.run(['./cold'],stdin=open('panel.in'),stdout=f,check=True)
def cases():
 ref=pd.read_csv('cold.csv').set_index(['key','X'])
 for line in open('panel.in'):
  key,*inp=line.split();it=iter(map(int,inp));kind,n,m,k,h=[next(it) for _ in range(5)]
  p=[next(it) for j in range(n)];D=[next(it) for j in range(k)]
  orders=[(next(it),next(it)) for _ in range(m)]
  for X in 'NIW':
   z=ref.loc[key,X];t0=timed()
   values=[(sum(p[j] for j in range(n) if s>>j&1),sum(w for a,w in orders if a&s==a)) for s in range(1<<n)]
   F=[max(v for t,v in values if t<=d) for d in D]
   oracle=timed()-t0
   assert F==list(map(int,z.F.split()))
   a=Model();r=a.var(1,sum(w for _,w in orders))
   for d,fd in reversed(list(zip(D,F))):
    x=[[a.var() for t in range(d)] for j in range(n)]
    if d==D[-1]:last=x
    for j in range(n):
     a.row([(v,1) for v in x[j]],hi=1)
     if d!=D[-1]:
      for t in range(d-h):a.row([(x[j][t],1),(last[j][t],-1)],0,0)
    for t in range(d):
     occ=[(x[j][u],1) for j in range(n) for u in range(max(0,t-p[j]+1),t+1)]
     a.row(occ,int(X=='N' or (X=='I' and t>=d-h)),1)
     if X=='I' and t:a.row(prev+[(v,-1) for v,_ in occ])
     prev=occ
    target=[(r,-1)]
    for mask,w in orders:
     y=a.var();target.append((y,1*-w))
     for j in range(n):
      if mask>>j&1:a.row([(y,1)]+[(x[j][u],-1) for u in range(d-p[j]+1)])
    a.row(target,hi=-fd)
   M=coo_array((a.V,(a.I,a.J)),shape=(len(a.hi),len(a.c))).tocsc()
   constraints=LinearConstraint(M,a.lo,a.hi)
   asm=timed()-t0-oracle
   start=timed()
   res=milp(a.c,integrality=1,bounds=Bounds(0,a.ub),constraints=constraints,options=dict(time_limit=max(.001,3-asm-oracle),mip_rel_gap=0,threads=1))
   opt=timed()-start
   bound=max(0,int(np.ceil(res.mip_dual_bound-1e-5))) if res.mip_dual_bound is not None else 0
   up=round(res.fun) if res.fun is not None else F[-1]
   assert bound<=z.truth<=up and (res.status!=0 or up==bound)
   yield dict(key=key,X=X,n=n,k=k,T=sum(p),supports=m,h=h,oracle=oracle,asm=asm,search=opt,total=opt+asm+oracle,status=res.status,lo=bound,hi=up,inc=int(res.fun is not None),gap=up-bound,relative=(up-bound)/max(1,up),nodes=res.mip_node_count,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':
 print('HiGHS',_Highs().version(),flush=True)
 prepare()
 write('panel.csv',cases())
