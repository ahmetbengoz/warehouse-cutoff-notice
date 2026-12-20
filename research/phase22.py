import os,sys,subprocess
from pathlib import Path
os.chdir('../cert');sys.path.insert(0,'.')
from study import *
z=sorted((int(l.split()[2]),i,l) for (i,m),l in waves.items() if m==1 and int(l.split()[2])>=25)
assert len(z)==105
cases=[]
for n,i,line in z[2::5]:
 T=sum(list(map(int,line.split()))[4:4+n])
 for s in (5,10,15):
  for b in (1,(s+1)//2,s):
   for w in [0,1]:
    cases.append(case(line,10,w,range(b,T+1,s),s,b,variant=3,limit=50000))
with open('../research/phases.csv','w') as f:
 print(header,file=f,flush=True)
 subprocess.run(['./cal'],input='\n'.join(cases)+'\n',text=True,stdout=f,check=True)
