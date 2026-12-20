"""Balanced sparse W benchmark. Shared exact informed values for both engines."""
from milp import *
from pathlib import Path
import random,subprocess,itertools,json,multiprocessing as mp
import sys
eight = "--eight" in sys.argv
def build():
 s=Path('../cert/calendar.cpp').read_text().replace('int R,limit','Clock::time_point deadline23;\nint R,limit')
 s=s.replace('if(++expanded>limit)','if(++expanded>limit||Clock::now()>=deadline23)')
 s=s.replace('F=kind?fullTables():oracle();','F.resize(T+1);for(int& v:F)cin>>v;int ms;cin>>ms;deadline23=start+chrono::milliseconds(ms);')
 Path('bench23.tmp.cpp').write_text(s)
 subprocess.run(['g++','-O3','-std=c++17','bench23.tmp.cpp','-o','bench23'],check=True)
def generate(n,i,pair,irregular):
 r=random.Random(23000+10*n+i)
 p=[r.randint(4,9) for j in range(n)]
 w=[r.randint(1,5) for j in range(n)]
 orders=[(j,) for j in range(n) for _ in range(w[j])]
 if pair:orders.extend((j,j+1) for j in range(0,n,2))
 T=sum(p)
 if eight:
  D=[int(T*x/100) for x in [7,17,27,37,47,57,67,77]] if not irregular else sorted(r.sample(range(T//15,4*T//5),8))
  return p,orders,D,[2,3,4,5,6][i]
 D=[int(T*x/100) for x in [15,30,45,60]] if irregular==0 else sorted(r.sample(range(T//10,2*T//3),4))
 return p,orders,D,[5,6,7,8,10][i]
def oracle(p,edges,mask=0):
 # Disjoint two-task blocks, conditional on completed tasks.
 T=sum(p);v=[0]*(T+1)
 for j in range(0,len(p),2):
  b=[e for e in edges if e[0]//2==j//2]
  opts=[]
  for bits in range(4):
   a=mask|(bits<<j)
   c=sum(p[k] for k in (j,j+1) if a>>k&1 and not mask>>k&1)
   opts.append((c,sum(all(a>>k&1 for k in e) for e in b)))
  v=[max(v[t-c]+g for c,g in opts if c<=t) for t in range(T+1)]
 return v
def run(args):
 n,i,pair,ir,limit=args
 p,E,D,h=generate(n,i,pair,ir);key=f'{n}_{i}_{pair}_{ir}'
 t=timed();F=oracle(p,E);oracleT=timed()-t
 start=timed()
 a=[key,0,h,1,3,200000,len(D),*D,0,0,0,n,len(E),*p]
 for e in E:a.extend([len(e),*e])
 a.extend([*F,max(1,int((limit-oracleT)*1000))])
 res=subprocess.check_output(['./bench23'],input=' '.join(map(str,a)),text=True).strip().split(',')
 wall=timed()-start
 _,init,lb,ub,visits,checks,_,_,_,us,road=res
 plan=[tuple(map(int,item.split(':'))) for item in road.split()]
 t=mask=0
 for s,j in plan:
  assert s>=t and not mask>>j&1
  t=s+p[j];mask|=1<<j
 def replay(d):
  mask=t=0
  for s,j in plan:
   if s>=d-h:break
   t=s+p[j]
   if t>d:return F[d]-oracle(p,E,mask)[0]
   mask|=1<<j
  return F[d]-oracle(p,E,mask)[d-max(t,d-h)]
 assert max(map(replay,D))==int(ub)
 start=timed();m=Model();loss=m.var(1,len(E))
 for d in reversed(D):
  x=[[m.var() for t in range(d)] for j in range(n)]
  if d==D[-1]:last=x
  for j in range(n):
   m.row([(v,1) for v in x[j]],hi=1)
   if d<D[-1]:
    for t in range(d-h):m.row([(x[j][t],1),(last[j][t],-1)],0,0)
  for t in range(d):m.row([(x[j][u],1) for j in range(n) for u in range(max(0,t-p[j]+1),t+1)],hi=1)
  row=[(loss,-1)]
  for e in sorted(set(E)):
   y=m.var();row.append((y,-E.count(e)))
   for j in e:m.row([(y,1)]+[(x[j][u],-1) for u in range(d-p[j]+1)])
  m.row(row,hi=-F[d])
 A=coo_array((m.V,(m.I,m.J)),shape=(len(m.hi),len(m.c))).tocsc()
 mat=LinearConstraint(A,m.lo,m.hi);asm=timed()-start
 start=timed();out=milp(m.c,integrality=1,bounds=Bounds(0,m.ub),constraints=mat,options=dict(time_limit=max(.001,limit-asm-oracleT),mip_rel_gap=0,threads=1))
 search=timed()-start
 lo=max(0,int(np.ceil(out.mip_dual_bound-1e-5))) if out.mip_dual_bound is not None else 0
 hi=round(out.fun) if out.fun is not None else F[D[-1]]
 assert max(int(lb),lo)<=min(int(ub),hi)
 return dict(key=key,n=n,rep=i,pair=pair,irreg=ir,budget=limit,T=sum(p),h=h,D=' '.join(map(str,D)),F=' '.join(str(F[d]) for d in D),oracle=oracleT,subprocess=wall,subset=int(us)/1e6,lb=int(lb),ub=int(ub),visits=int(visits),checks=int(checks),plan=road,assembly=asm,milp=search,lo=lo,hi=hi,inc=int(out.fun is not None),status=out.status)
if __name__=='__main__':
 build()
 jobs=list(itertools.product([10,14,18,22,30],range(5),range(2),range(2),[3]))
 if not eight:jobs+=list(itertools.product([18,30],[0],[1],range(2),[30,60]))
 with mp.Pool(4) as pool:write('hard23.csv' if eight else 'bench23.csv',pool.imap(run,jobs,chunksize=1))
