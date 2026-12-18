from inputs import *
rng=np.random.default_rng(411)
with open('shocks.csv','w') as f:
 proc=subprocess.Popen(['./shocks'],text=True,stdin=subprocess.PIPE,stdout=f)
 for row in open('warehouse.in'):
  key,_,n,m,k,h,*a=row.split()
  if key[0]!='Q' or not key.endswith('_1') or int(n)>10:continue
  i,mode,s,b,lead,dt=map(int,key[1:].split('_'))
  if s!=5 or b!=5:continue
  print(row.strip(),80,file=proc.stdin)
  p=np.array(a[:int(n)],dtype=int)
  for dist in [1,2]:
   for cv in [.05,.1,.2,.3]:
    for j in range(10):
     v=np.log1p(cv*cv)
     z=rng.lognormal(-v/2,np.sqrt(v),len(p)) if dist==1 else rng.gamma(cv**-2,cv**2,len(p))
     print(dist,round(cv*100),j,*np.maximum(1,np.rint(p*z)).astype(int),file=proc.stdin)
 proc.stdin.close();assert proc.wait()==0
