"""Generate deterministic cases and retain witnesses. Run from cert/."""
import csv, subprocess, sys, random, os, time
from concurrent.futures import ThreadPoolExecutor
P={(int(r['id']),int(r['mode']),int(r['h'])):r for r in csv.DictReader(open('../extension/portfolio.csv'))}
waves={tuple(map(int,L.split()[:2])):L.strip() for L in open('../extension/waves.txt')}
def case(line,h,wait,D=(),step=0,off=0,variant=0,limit=50000,tiny=0):
 i,mode,n,m,*rest=map(int,line.split())
 seed=P[i,mode,h]['sequence'].strip() if not tiny and h in (0,10) else ''
 key=','.join(map(str,[i,mode,n,m,h,step,off,wait,variant]))
 return ' '.join(map(str,[key,tiny,h,wait,variant,limit,len(D),*D,n if seed else 0,seed,line]))
def batch(lines):
 return subprocess.run(['./cal'],input='\n'.join(lines)+'\n',text=True,stdout=subprocess.PIPE,check=True).stdout.splitlines()
header='id,mode,n,m,h,step,phase,wait,variant,initial,lb,ub,expanded,checks,skipped,pruned,hits,us,plan'
def run(cases,name):
 jobs=int(os.getenv("WORKERS",6))
 lines=list(cases)
 with ThreadPoolExecutor(jobs) as pool,open(name+'.csv','w') as f:
  print(header,file=f)
  for part in pool.map(batch,[lines[i::jobs] for i in range(jobs)]):
   for r in part:print(r,file=f)
   f.flush()
def synthetic():
 rng=random.Random(310592)
 for n in (10,14,18):
  for i in range(30):
   p=[rng.randint(4,16) for _ in range(n)]
   base=[[j] for j in range(n)]
   for mode in (1,2,3):
    es=base+[sorted(rng.sample(range(n),mode)) for _ in range(3*n)]
    u=n*100+i
    yield u,mode,' '.join(map(str,[u,mode,n,len(es),*p,*(v for e in es for v in (len(e),*e))]))
def study(name):
 if name in ('initial','displaced'):
  group='small' if name=='initial' else 'jitter'
  pairs={}
  for r in csv.DictReader(open(group+'.csv')):
   i,m,h,step,off,w=map(int,[r[x] for x in ('id','mode','h','step','phase','wait')])
   pairs.setdefault((i,m,h,step,off),{})[w]=int(r['ub'])
  for (i,m,h,step,off),x in pairs.items():
   if x[0]==x[1]:continue
   line=waves[i,m];n=int(line.split()[2]);T=sum(list(map(int,line.split()))[4:4+n])
   D=range(off,T+1,step)
   if name=='displaced':D=sorted({t+b for t in D for b in (-1,0,1) if 1<=t+b<=T})
   yield case(line,h,0,D,step,off,5,500000)
  return
 if name=='retry':
  for group in ('dense','large'):
   for x in csv.DictReader(open(group+'.csv')):
    if x['variant']=='0' and x['lb']!=x['ub']:
     line=waves[int(x['id']),int(x['mode'])]
     step=int(x['step']);n=int(x['n']);T=sum(list(map(int,line.split()))[4:4+n])
     yield case(line,int(x['h']),int(x['wait']),range(step,T+1,step) if step else (),step,step,variant=3 if step else 4,limit=200000)
  return
 if name=='random':
  for i,mode,line in synthetic():
   n=int(line.split()[2]);T=sum(list(map(int,line.split()))[4:4+n])
   for w,v in [(0,0),(1,0),(1,1)]:
    yield case(line,10,w,range(10,T+1,10),10,10,v,50000,2)
  return
 for (i,mode),line in waves.items():
  _,_,n,m,*r=map(int,line.split());T=sum(r[:n])
  if name=='dense' and n>=25:
   for h in [0,10]:
    for v in [0,2]:yield case(line,h,0,variant=v,limit=100000)
  if name in ('small','jitter') and 3<=n<=12:
   for step in (5,10,15):
    for off in range(1,step+1):
     for h in (5,10):
      D=range(off,T+1,step)
      if name=='jitter':D=sorted({x+b for x in D for b in (-1,0,1) if 1<=x+b<=T})
      for w in [0,1]:yield case(line,h,w,D,step,off,limit=50000)
  if name=='large' and n>=25 and mode==1:
   for step in [5,10,15]:
    for off in [step]:
     for w in [0,1]:yield case(line,10,w,range(off,T+1,step),step,off,limit=5000)
if __name__=='__main__':
 for name in sys.argv[1:]:run(study(name),name)
