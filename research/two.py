"""Two deadlines. Enumerate affordable order unions, then optimize shared filler."""
from inputs import *
from time import perf_counter
def two(p,E,w,d1,d2):
 def cost(x):return sum(p[j] for j in x)
 alljobs=set(range(len(p)))
 def fill(s,cap):
  bits=1;mask=(1<<(cap+1))-1
  for j in sorted(s):bits|=(bits<<p[j])&mask
  return bits
 def best(bits,k):return (bits&((1<<(k+1))-1)).bit_length()-1
 valid=[e for e in E if cost(e)<=d2]
 sets={frozenset()}
 for e in valid:sets|={x|e for x in sets if cost(x|e)<=d2}
 vals={x:sum(v for e,v in zip(E,w) if e<=x) for x in sets}
 opt=[max(vals[x] for x in sets if cost(x)<=d) for d in [d1,d2]]
 X,Y=[[x for x in sets if cost(x)<=d and vals[x]==v] for d,v in zip([d1,d2],opt)]
 hn=hw=d1
 for x in X:
  for y in Y:
   if cost(x|y)<=d2:hn=hw=0;continue
   a=d1-cost(x);b=d2-cost(y)
   left=fill(x-y,b);right=fill(y-x,a)
   lw=cost(x-y)-best(left,b);rw=cost(y-x)-best(right,a)
   hw=min(hw,max(0,lw,rw-d2+d1))
   rest=fill(alljobs-(x|y),min(a,b));shared=cost(x&y)
   while rest:
    bit=rest&-rest;t=bit.bit_length()-1;rest-=bit
    hn=min(hn,max(0,d1-shared-t-best(left,b-t)-best(right,a-t)))
 assert 0<=hn-hw<=d2-d1-1
 return dict(d1=d1,d2=d2,eligible=len(valid),unions=len(sets),F1=opt[0],F2=opt[1],hn=hn,hw=hw,saved=hn-hw)
def check():
 checks=[];rng=random.Random(920)
 for i in range(500):
  n=3+i%7;p=[rng.randint(1,9) for j in range(n)]
  E=[set(rng.sample(range(n),rng.randint(1,3))) for j in range(n+3)]
  w=[rng.randint(1,7) for _ in E];a,b=sorted(rng.sample(range(1,sum(p)+1),2))
  checks.append((line(str(i),p,E,w,[a,b],0,1),two(p,E,w,a,b)))
 from io import StringIO
 ans=pd.read_csv(StringIO(subprocess.check_output(['./solve'],input='\n'.join(x for x,y in checks),text=True)))
 for k,(_,y) in enumerate(checks):
  assert (ans.hn[k],ans.hw[k])==(y['hn'],y['hw'])
 print('500 pairs of zero-loss thresholds agree')
if __name__=='__main__':
 results=[]
 import json
 for name,p,E,w,c in json.loads(Path("early.json").read_text()):
  E=list(map(set,E))
  costs=sorted(sum(p[j] for j in e) for e in E)
  for lo,hi in [(1,5),(5,12),(12,25)]:
   t=perf_counter();x=two(p,E,w,costs[lo-1],costs[hi-1])
   results.append(dict(name=name,n=len(p),C=c,lo=lo,hi=hi,**x,sec=perf_counter()-t))
 pd.DataFrame(results).to_csv('two.csv',index=False)
 check()
