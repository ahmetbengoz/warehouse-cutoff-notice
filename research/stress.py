from pathlib import Path
import numpy as np,subprocess
rng=np.random.default_rng(43361)
src=Path('shocks.cpp').read_text()
a=src.index('   Solver real')
b=src.index('  }\n }\n}',a)
src=src[:a]+'''   if(!u)continue;
   for(int rad=0;rad<2;rad++){
    set<int> ds;
    for(int x:D)for(int j=-60*rad;j<=60*rad;j+=60)if(x+j>0)ds.insert(x+j);
    V E(ds.begin(),ds.end());
    Solver real(q,E,f);int a=0,b=0;
    for(int d:E){a=max(a,deployed(v,real,pn,h,d));b=max(b,deployed(v,real,pw,h,d));}
    cout<<key<<","<<dist<<","<<cv<<","<<rep<<","<<N<<","<<W<<","<<a<<","<<b<<","<<rad<<"\\n";
   }
'''+src[b:]
Path('stress.tmp.cpp').write_text(src.replace('knownN,knownW','radius'))
subprocess.run(['g++','-O3','-std=c++17','stress.tmp.cpp','-o','stress'],check=True)
with open('stress.csv','w') as f:
 proc=subprocess.Popen(['./stress'],text=True,stdin=subprocess.PIPE,stdout=f)
 for row in open('warehouse.in'):
  key,_,n,m,k,h,*a=row.split()
  if key[0]!='Q' or not key.endswith('_1') or int(n)>10:continue
  i,mode,s,b,lead,dt=map(int,key[1:].split('_'))
  if s!=5 or b!=5:continue
  print(row.strip(),42,file=proc.stdin)
  p=np.array(a[:int(n)],dtype=int);v=np.log1p(.01)
  for rep in range(10):
   u=rng.normal();z=rng.normal(size=len(p))
   for corr in [0,.3,.6,1]:
    shock=np.exp(-v/2+np.sqrt(v)*(np.sqrt(corr)*u+np.sqrt(1-corr)*z))
    print(1,round(corr*100),rep,*np.maximum(1,np.rint(p*shock)).astype(int),file=proc.stdin)
  for bias in [-10,10]:
   print(2,bias,0,*np.rint(p*(1+bias/100)).astype(int),file=proc.stdin)
 proc.stdin.close();assert proc.wait()==0
