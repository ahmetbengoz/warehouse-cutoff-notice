"""Independent per-tick enumeration adapted from a supplied computational check."""
import random, functools, math, statistics, json
rng=random.Random(20261220)

def make(p,orders):
 n=len(p); m=1<<n; C=[sum(p[j] for j in range(n) if a>>j&1) for a in range(m)]; f=[sum(w for e,w in orders if a&e==e) for a in range(m)]; T=sum(p)
 F=[max(f[a] for a in range(m) if C[a]<=t) for t in range(T+1)]
 @functools.lru_cache(None)
 def v(a,k):return max(f[b] for b in range(m) if b&a==a and C[b]-C[a]<=k)
 def solve(D,h,cls='W',nom=None,cap=None,kmax=None):
  D=tuple(D); nom=set(nom or D); last=max(max(0,d-h) for d in D); events={t:[] for t in range(last+1)}
  for d in D:events[max(0,d-h)].append(d)
  inf=10**9
  @functools.lru_cache(None)
  def go(t,a,j,rem,started,wasidle,k):
   cost=0
   for d in events[t]:
    z=F[d]-(v(a,d-t) if j<0 else f[a] if rem>d-t else v(a|1<<j,d-t-rem))
    if cap is not None and d in nom and z>cap:return inf
    cost=max(cost,z)
   if t==last:return cost
   if j>=0:
    nxt=go(t+1,a|1<<j,-1,0,True,False,k) if rem==1 else go(t+1,a,j,rem-1,True,False,k)
    return max(cost,nxt)
   res=inf
   if cls=='W' or (cls=='I' and not started) or a==m-1:
    nk=k+int(started and not wasidle and a!=m-1) if kmax is not None else 0
    if kmax is None or nk<=kmax:res=go(t+1,a,-1,0,started,True,nk)
   for q in range(n):
    if a>>q&1:continue
    z=go(t+1,a|1<<q,-1,0,True,False,k) if p[q]==1 else go(t+1,a,q,p[q]-1,True,False,k)
    res=min(res,z)
   return max(cost,res)
  return go(0,0,-1,0,False,False,0)
 return C,f,F,solve

def inst():
 n=rng.randint(3,5); p=[rng.randint(1,6) for _ in range(n)]; orders=[]
 for _ in range(rng.randint(n,2*n+2)):
  e=sum(1<<j for j in rng.sample(range(n),rng.randint(1,min(3,n))));orders.append((e,rng.randint(1,5)))
 T=sum(p); D=sorted(rng.sample(range(1,T),rng.randint(2,min(5,T-1))))
 return p,orders,D
checks=dict(nesting=0,monotonicity=0,compression=0,attainable=0,pause=0,two_deadline=0,reward=0,unit=0); fails=[]; wins=[]
def check(key,cond,ctx):
 checks[key]+=1
 if not cond and len(fails)<20:fails.append([key,ctx])
for i in range(240):
 p,o,D=inst();C,f,F,sol=make(p,o);g=max([0]+[b-a-1 for a,b in zip(D,D[1:])]); L=D[-1]; N=[sol(D,h,'N') for h in range(L+1)]; W=[sol(D,h) for h in range(L+1)]
 for h in range(L+1):
  I=sol(D,h,'I');check('nesting',W[h]<=I<=N[h], [p,o,D,h]);check('compression',N[min(h+g,L)]<=W[h],[p,o,D,h]);check('pause',sol(D,h,kmax=max(0,len(D)-2))==W[h],[p,o,D,h]);
  if h:check('monotonicity',N[h]<=N[h-1] and W[h]<=W[h-1],[p,o,D,h]);
  B=max(sum(w for e,w in o if e&a) for a,c in enumerate(C) if c<=h);check('reward',N[h]-W[h]<=B,[p,o,D,h]);
  for r in {W[h],max(0,N[h]-1)}:
   if W[h]>r:continue
   S=L-next(t for t,x in enumerate(F) if x>=F[L]-r);q=0
   for d in D:
    if d<=h or F[d]<=r:continue
    M=max(d+x-max(u for u in D if u<=d+x) for x in range(min(S,L-d)+1));q=max([q]+[d-h-s for s in C if 0<d-h-s<=M])
   check('attainable',N[min(h+q,L)]<=r,[p,o,D,h,r,q]);
  if N[h]>W[h]:wins.append((p,o,D,h,N[h],W[h]))
 if len(D)==2:
  a,b=D; delta=b-a
  for r in {0,1,N[0]}:
   pairs=[(x,y) for x in range(len(C)) for y in range(len(C)) if C[x]<=a and C[y]<=b and f[x]>=F[a]-r and f[y]>=F[b]-r];nested=any(x&y==x for x,y in pairs)
   hn=0 if nested else min(a-C[x&y] for x,y in pairs);hw=0 if nested else min(max(0,C[x&~y],C[y&~x]-delta) for x,y in pairs)
   check('two_deadline',hn==next(h for h,z in enumerate(N) if z<=r) and hw==next(h for h,z in enumerate(W) if z<=r),[p,o,D,r,hn,hw])
 # separate unit duration version, calendar on new horizon
 pu=[1]*len(p); Du=sorted(rng.sample(range(1,len(p)),2));_,_,_,su=make(pu,o)
 for h in range(Du[-1]+1):check('unit',su(Du,h,'N')==su(Du,h),[pu,o,Du,h])
assert not fails
print(checks,sum(checks.values()))
import pandas as pd
cap=pd.read_csv('cap22.csv')
count=0
for row in open('target.in'):
 key,*a=row.split();it=iter(map(int,a));kind,n,m,k,h=[next(it) for i in range(5)]
 p=[next(it) for j in range(n)];D=[next(it) for j in range(k)]
 orders=[(next(it),next(it)) for j in range(m)]
 C,f,F,sol=make(p,orders)
 for x in cap.loc[cap.key==key].itertuples():
  E=sorted({d+j for d in D for j in range(-x.radius,x.radius+1) if 1<=d+j<=sum(p)})
  assert sol(E,h,'NW'[x.policy],D,x.cap)==x.wide
  count+=1
print(count,'cap checks')
for m in [2,3,7,100,1000]:
 _,_,_,f=make([2,5],[(1,1),(2,m)])
 d=[3,6];e=list(range(2,8))
 assert [f(d,2,'N'),f(d,2),f(e,2,'N'),f(e,2),f(e,2,'W',d,0),f(e,2,'W',d,1)]==[1,0,1,1,m,1]
print('Five reversal witnesses verified')
print('Sharp pause construction')
for k in range(1,7):
 h=k+1;p=[h+k+1]*(k+1)+[h];orders=[(1<<j,2) for j in range(k+1)]+[(1<<(k+1),1)]
 D=sorted([i*(h+k+1)+i-1 for i in range(1,k+2)]+[i*(h+k+1)+i+h for i in range(1,k+1)])
 for extra in [[],[1]]:
  d=extra+D;_,_,F,solve=make(p,orders)
  assert (len(d)-1)//2==k
  a,b=[solve(d,h,kmax=j) for j in [k-1,k]]
  print(k,len(d),a,b,flush=True)
  assert a>0 and b==0
print("Independent pairing bound tests")
rng.seed(88176);trials=0
for i in range(350):
 p,o,D=inst();C,f,F,sol=make(p,o)
 for h in range(D[-1]+1):
  assert sol(D,h,kmax=(len(D)-1)//2)==sol(D,h)
  trials+=1
a=pd.read_csv("pauses.csv").merge(pd.read_csv("features.csv",usecols=['key','K']),on='key')
assert (a.kstar<=(a.K-1)//2).all()
print(trials,len(a))
