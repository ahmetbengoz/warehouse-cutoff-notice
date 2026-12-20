"""Smallest nominal sacrifice that matches dispatch designed for a wider set."""
from pathlib import Path
import pandas as pd, subprocess, hashlib
import sys
z=pd.read_csv('features.csv').set_index('key')
z=z.loc[z.N>z.W]
# Preserve nominal N and W, together with the wider N values previously verified.
s=Path('frontier22.cpp').read_text().replace('int N,W,n','int ref[3],N,W,n').replace('cin>>N>>W>>key','cin>>N>>W>>ref[1]>>ref[2]>>key')
s=s.replace('for(int w:{0,1})','for(int w:{1})').replace('set<int> caps={sol.F[sol.L]};','set<int> caps;')
s=s.replace('for(int e=0;e<=3;e++){caps.insert(base+e);caps.insert(N+e);}', 'for(int c=W;c<=ref[rad];++c)caps.insert(c);')
Path('retain.tmp.cpp').write_text(s)
subprocess.run(['g++','-O3','-std=c++17','retain.tmp.cpp','-o','retain.tmp'],check=True)
lines=[' '.join(str(int(z.at[x,v])) for v in ['N','W','ON1','ON2'])+' '+l for l in open('warehouse.in') if (x:=l.split()[0]) in z.index]
with open('retain.csv','w') as f:subprocess.run(['./retain.tmp'],input=''.join(lines),text=True,stdout=f,check=True)
r=pd.read_csv('retain.csv')
assert len(lines)==735
orig=pd.read_csv('cap22.csv').query('policy==1')
t=orig.merge(r,on=['key','radius','cap'])
assert (t.wide_x==t.wide_y).all()
assert r.groupby(['key','radius']).wide.diff().fillna(0).le(0).all()
for rad in (1,2):
 a=r[r.radius==rad].join(z,on='key')
 a['req']=a['ON'+str(rad)]
 a['shift']=a.cap-a.W
 sub=a[a.wide<=a.req].groupby('key').first()
 assert len(sub)==735
 assert (sub.nominal==sub.cap).all()
 print('Radius',rad,'rows',len(a),'max concession',sub['shift'].max())
 print('Complete advantage / part / none / worse',int((sub.cap==sub.W).sum()),int(((sub.cap>sub.W)&(sub.cap<sub.N)).sum()),int((sub.cap==sub.N).sum()),int((sub.cap>sub.N).sum()))
 print(pd.crosstab(sub.gain,sub['shift']))
 print('cohort mean share retaining at least one', (sub.cap<sub.N).groupby(sub.id).mean().mean())
 print('retained fraction of aggregate', (sub.N-sub.cap).clip(lower=0).sum(),sub.gain.sum())
 print('separate one-order gains',pd.crosstab(sub.gain==1,sub['shift']))
print(len(t),'overlapping optimum checks')
digest=hashlib.sha256(Path('retain.csv').read_bytes()).hexdigest()
print('SHA256',digest)
if '--init' in sys.argv:Path('reference/retain.sha256').write_text(digest+'  retain.csv\n')
else:assert digest==Path('reference/retain.sha256').read_text().split()[0]
subprocess.run(['g++','-O3','-std=c++17','audit_retain.cpp','-o','audit_retain'],check=True)
with open('inverse.csv','w') as f:
 print('key,radius,wideN,leastNominal',file=f,flush=True)
 subprocess.run(['./audit_retain'],input=''.join(l for l in open('warehouse.in') if l.split()[0] in z.index),text=True,stdout=f,check=True)
d=pd.read_csv('inverse.csv')
assert len(d)==1470 and not d.duplicated(['key','radius']).any()
for rad in (1,2):
 a=d[d.radius==rad].set_index('key')
 assert (a.wideN==z.loc[a.index,'ON'+str(rad)]).all()
 merged=r.loc[r.radius==rad].join(a[['wideN']],on='key')
 optimal=merged[merged.wide<=merged.wideN].groupby('key').cap.min()
 assert len(optimal)==735 and (optimal==a.loc[optimal.index,'leastNominal']).all()
print('Independent inverse DP matches',len(d),'wide dispatch and nominal retention optima')
