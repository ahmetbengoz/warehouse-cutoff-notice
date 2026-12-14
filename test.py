"""Independent policy enumeration. Reoptimize over all permutations with identical started jobs."""
from itertools import permutations,accumulate
import subprocess,random,csv,io
rng=random.Random(301)
tested=0
for n in range(2,7):
 jobs=list(permutations(range(n)))
 data=[[rng.randrange(1,2**n) for _ in range(rng.randrange(5,35))] for _ in range(8)]
 inp=''.join(' '.join(map(str,[i,len(b),*b]))+'\n' for i,b in enumerate(data))
 rows=csv.DictReader(io.StringIO(subprocess.check_output(['./notice',str(n)],input=inp,text=True)))
 for row in rows:
  p=list(map(int,row['durations']))
  b=data[int(row['id'])]
  T=sum(p)
  times=[list(accumulate(p[i] for i in seq)) for seq in jobs]
  scores=[]
  for seq,ts in zip(jobs,times):
   ends=[max(ts[seq.index(i)] for i in seq if mask>>i&1) for mask in b]
   scores.append([sum(e<=t for e in ends) for t in range(T+1)])
  opt=list(map(max,zip(*scores)))
  assert min(max(x-y for x,y in zip(opt,s)) for s in scores)==int(row['minimax'])
  def need(s):
   return max(next(i for i,v in enumerate(s) if v>=opt[t])-t for t in range(T+1))
  assert min(map(need,scores))==int(row['buffer'])
  todo={0,1,2,5,-1,-2}
  for h in range(T+1):
   worst={b:[0]*len(jobs) for b in range(3)}
   for t in range(1,T+1):
    keys=[seq[:sum(s<t-h for s in [0]+ts[:-1])] for seq,ts in zip(jobs,times)]
    best={}
    for key,s in zip(keys,scores):best[key]=max(best.get(key,0),s[t])
    for b0 in worst:worst[b0]=[max(w,opt[max(0,t-b0)]-best[k]) for w,k in zip(worst[b0],keys)]
   for tol in list(todo):
    if min(worst[max(0,-tol)])<=max(tol,0):
     assert h==int(row['h'+str(tol) if tol>=0 else 'hB'+str(-tol)]),row
     if tol==0: assert worst[0][jobs.index(tuple(ord(i)-65 for i in row['path']))]==0
     todo.remove(tol)
   if not todo:break
  assert not todo
  tested+=1
print(tested,'enumeration checks passed')
