"""Small nonmatching order encodings. Sparse labels (live support profile, cost)."""
import pandas as pd,numpy as np,time,itertools
from milp import write
from two import two
def parse(l):
 key,*a=l.split();it=iter(map(int,a));kind,n,m,k,h=[next(it) for i in range(5)]
 p=[next(it) for j in range(n)];D=[next(it) for j in range(k)]
 orders=[(next(it),next(it)) for j in range(m)]
 return key,p,D,orders
def run(p,E,typ):
 n=len(p);bits=list(range(n));deg=lambda j:sum(x>>j&1 for x,w in E)
 tick=time.perf_counter()
 def width(a):return sum(0<(x&a)<x for x,w in E)
 todo=bits[:];seq=[];done=0
 while todo:
  j=min(todo,key=lambda j: j if typ==0 else (-deg(j),j) if typ==1 else (width(done|1<<j),-deg(j),j))
  done|=1<<j;todo.remove(j);seq.append(j)
 order=time.perf_counter()-tick
 tick=time.perf_counter()
 d={(0,0):0};left=0;b=0;peak=1
 for j in seq:
  left|=1<<j;b=max(b,width(left))
  opening=touch=closing=0;wts=[]
  for i,(x,w) in enumerate(E):
   if x>>j&1:
    touch|=1<<i
    if x&left==1<<j:opening|=1<<i
    if x&~left==0:closing|=1<<i;wts.append((1<<i,w))
  nxt={}
  for (active,c),val in d.items():
   omit=(active&~touch,c)
   nxt[omit]=max(nxt.get(omit,0),val)
   now=active|opening
   take=(now&~closing,c+p[j])
   nxt[take]=max(nxt.get(take,0),val+sum(w for bit,w in wts if bit&now))
  d=nxt;peak=max(peak,len(d))
 f=np.zeros(sum(p)+1,int)
 for (a,c),v in d.items():assert not a;f[c]=v
 return np.maximum.accumulate(f),b,peak,order,time.perf_counter()-tick
def cases():
 for typ in ['random','cluster','hub','SUKP']:
  data='external' if typ=='SUKP' else 'synth'
  rows=[parse(l) for l in open(data+'.in') if int(l.split()[2])==12 and (l.startswith('sukp') if typ=='SUKP' else l.split('_')[1]==typ)]
  for i,(key,p,D,E) in enumerate(rows[:12]):
   F=np.zeros(sum(p)+1,int)
   for a in range(1<<len(p)):
    c=sum(v for j,v in enumerate(p) if a>>j&1)
    F[c]=max(F[c],sum(w for x,w in E if a&x==x))
   F=np.maximum.accumulate(F)
   for r in range(3):
    mode=(r+i)%3
    f,b,peak,o,t=run(p,E,mode)
    assert np.array_equal(f,F)
    yield dict(group=typ,key=key,mode=mode,width=b,peak=peak,ordering=o,oracle=t)
def date():
 import subprocess,io
 rng=np.random.default_rng(535)
 from inputs import line
 rows=[]
 for j in range(36):
  n=6+j%9;p=rng.integers(1,8,n).tolist();a,b=sorted(rng.choice(np.arange(1,sum(p)+1),2,replace=False).tolist())
  E=[set(rng.choice(n,int(rng.integers(1,4)),replace=False).tolist()) for _ in range(n+3)]
  w=rng.integers(1,9,n+3).tolist()
  t=time.perf_counter();q=two(p,E,w,a,b);t=time.perf_counter()-t
  rows.append((line(str(j),p,E,w,[a,b],0,1),q,t))
 out=pd.read_csv(io.StringIO(subprocess.check_output(['./dated'],input='\n'.join(x for x,y,t in rows),text=True)))
 for i,(_,y,t) in enumerate(rows):
  assert (out.hn[i],out.hw[i])==(y['hn'],y['hw'])
  yield dict(key=i,n=out.n[i],special=t,subset=out.total[i],**y)
write('encoding.csv',cases())
write('dated.csv',date())
