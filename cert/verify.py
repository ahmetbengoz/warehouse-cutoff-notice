"""Independent time-expanded Bellman recursion, subset checks and plan replay."""
from functools import lru_cache
import random,csv,sys
from itertools import combinations
from study import case,batch,waves,header,synthetic
def unpack(line):
 i,m,n,l,*raw=map(int,line.split());p=raw[:n];it=iter(raw[n:])
 es=[tuple(next(it) for _ in range(k)) for k in it]
 assert len(es)==l
 return p,es
def direct(p,es):
 n=len(p);masks=[sum(1<<j for j in e) for e in es]
 costs=[sum(d for j,d in enumerate(p) if x>>j&1) for x in range(1<<n)]
 values=[sum(x&e==e for e in masks) for x in range(1<<n)]
 @lru_cache(None)
 def opt(a,b):return max(values[x] for x in range(1<<n) if (x&a)==a and costs[x]-costs[a]<=b)
 return opt
def brute(p,D,h,wait,opt):
 # Every available job or a one-tick wait. No label dominance or jump rule.
 @lru_cache(None)
 def go(a,t):
  if t+h>=max(D) or a==(1<<len(p))-1:return 0
  def act(b,u):
   return max([go(b,u)]+[opt(0,d)-(opt(a,0) if d<u else opt(b,d-u)) for d in D if t<d-h<=u])
  options=[act(a|1<<j,t+v) for j,v in enumerate(p) if not a>>j&1]
  if wait:options.append(act(a,t+1))
  return min(options)
 return go(0,0)
def tiny():
 rng=random.Random(92611)
 lines=[];expected=[]
 for i in range(200):
  n=2+i%6;p=[rng.randint(1,6) for _ in range(n)]
  es=[sorted(rng.sample(range(n),rng.randint(1,min(4,n)))) for _ in range(2*n)]
  line=' '.join(map(str,[i,0,n,len(es),*p,*(v for e in es for v in [len(e),*e])]))
  T=sum(p);opt=direct(p,es)
  D=sorted(rng.sample(range(1,T+1),min(T,rng.randint(2,7))))
  for C in (D,list(range(1,T+1))):
   g=max([0]+[b-a-1 for a,b in zip(C,C[1:])]);results=[]
   for h in range(5):
    q=[]
    for w in (0,1):
     v=brute(p,C,h,w,opt);q.append(v)
     lines.append(case(line,h,w,C,tiny=1));expected.append(v)
    assert q[1]<=q[0]
    if h>=g:assert q[0]<=results[h-g][1] if g else q[0]==q[1]
    results.append(q)
 for g in range(1,10):
  line=f'0 0 2 3 {g+1} {2*g+2} 1 0 1 1 1 1'
  for h,w,r in [(g,1,1),(g+1,1,0),(min(10,2*g),0,1)]:
   lines.append(case(line,h,w,[2*g+1,3*g+2],tiny=1));expected.append(r)
 rows=list(csv.DictReader([header]+batch(lines)));assert len(rows)==len(expected)
 for x,y in zip(rows,expected):assert int(x['lb'])==int(x['ub'])==y,(x,y)
 print('PASS 4000 time-expanded optima and 27 boundary tests')
# Track failed (skipped job) order IDs, scanning right to left. At each score
# retain the minimum cost. Different from the capacity-indexed forward solver.
def alternative(p,es):
 T=sum(p);dp={(frozenset(),0):0}
 for j in reversed(range(len(p))):
  touching={i for i,e in enumerate(es) if j in e};end={i for i in touching if es[i][0]==j}
  q={}
  for (lost,v),c in dp.items():
   for pick in (0,1):
    gone=lost if pick else lost|touching
    k=(gone-end,v+len(end-gone));q[k]=min(q.get(k,T+1),c+p[j]*pick)
  dp=q
 F=[0]*(T+1)
 for (_,v),c in dp.items():F[c]=max(F[c],v)
 for k in range(1,T+1):F[k]=max(F[k],F[k-1])
 return F
def replay_engine(line,synthetic=False):
 p,es=unpack(line);T=sum(p);n=len(p)
 if synthetic:
  import numpy as np
  a=np.arange(1<<n);v=np.zeros_like(a);t=np.zeros_like(a)
  for e in es:
   b=sum(1<<j for j in e);v+=(a&b)==b
  for j,d in enumerate(p):t+=d*((a>>j)&1)
  F=np.zeros(T+1,dtype=int);np.maximum.at(F,t,v);F=np.maximum.accumulate(F).tolist()
 else:F=alternative(p,es)
 assert F[-1]==len(es) and min(p)>=4
 need=[sum(1<<j for j in e) for e in es]
 @lru_cache(1024)
 def gain(a):
  # Enumerate feasible next singles and pairs; count newly closed orders by masks.
  missing={};tot=0
  for e in need:
   b=e&~a
   if not b:tot+=1
   else:missing[b]=missing.get(b,0)+1
  rem=[j for j,d in enumerate(p) if d<=10 and not a>>j&1];g=[0]*11
  for i in rem:g[p[i]]=max(g[p[i]],missing.get(1<<i,0))
  for i,j in combinations([i for i in rem if p[i]<=6],2):
   k=p[i]+p[j]
   if k<=10:g[k]=max(g[k],sum(missing.get(b,0) for b in [1<<i,1<<j,(1<<i)+(1<<j)]))
  for k in range(1,11):g[k]=max(g[k-1],g[k])
  return [v+tot for v in g]
 def replay(row,jitter):
  h,step,off=map(int,[row['h'],row['step'],row['phase']])
  D=list(range(off,T+1,step)) if step else list(range(1,T+1))
  if jitter:D=sorted({d+b for d in D for b in (-1,0,1) if 1<=d+b<=T})
  plan=[tuple(map(int,x.split(':'))) for x in row['plan'].split()]
  t=0;a=0;worst=0;k=0;old=0
  for d in D:
   if d<=h:continue
   while k<len(plan) and plan[k][0]<d-h:
    s,j=plan[k];assert s>=t and not a>>j&1
    if row['wait']=='0' and (k or row['variant']!='5'):assert t==s
    old=a;a|=1<<j;t=s+p[j];k+=1
   v=gain(old)[0] if t>d else gain(a)[d-max(t,d-h)]
   assert v<=F[d];worst=max(worst,F[d]-v)
  assert worst==int(row['ub']),(row,worst)
 return replay
def replay():
 syn={(i,m):l for i,m,l in synthetic()}
 for name in ['small','jitter','dense','large','retry','random','initial','displaced']:
  @lru_cache(2)
  def build(i,m):return replay_engine((syn if name=='random' else waves)[i,m],name=='random')
  rows=sorted(csv.DictReader(open(name+'.csv')),key=lambda x:(x['id'],x['mode']))
  for r in rows:build(int(r['id']),int(r['mode']))(r,name in ('jitter','displaced'))
  print('PASS',name,len(rows),'witnesses',flush=True)
if __name__=='__main__':tiny();replay()
