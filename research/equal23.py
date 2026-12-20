from inputs import *
from pathlib import Path
src=Path('audit_retain.cpp').read_text()
src=src.replace('for(int waiting:{0,1})','for(int stage:{0,1,2})').replace('vector<vector<int>> cost','int waiting=stage==2;vector<vector<int>> cost').replace('waiting&&t>0','stage&&t>0').replace('if(!waiting||','if(!stage||').replace('if(!waiting)wide','if(!stage)wide')
Path('second23.tmp.cpp').write_text(src)
Path('lex.inc').write_text(Path('tie.cpp').read_text().split('int main()')[0])
for f,o in [('equal23','equal23'),('second23.tmp','second23')]:
 subprocess.run(['g++','-O3','-std=c++17',f+'.cpp','-o',o],check=True)
rows=[s for s in open('warehouse.in') if s.startswith('A')]
for i,m,p,E in warehouse():
 ix=list(range(len(E)));random.Random(230000+i).shuffle(ix)
 for den,val in [(10,5),(20,20)]:
  w=[1]*len(E)
  for j in ix[:(len(E)+den//2)//den]:w[j]=val
  for s in (5,10,15):
   for h in (5,10):
    rows.append(line(f'P{val}_A{i}_{m}_{s}_{s}_{h}',p,E,w,list(range(s,sum(p)+1,s)),h,2)+'\n')
assert len(rows)==39360+2*3936
Path('equal23.in').write_text(''.join(rows))
for fn,out in [('equal23','equal23.csv'),('second23','second23.csv')]:
 with open(out,'w') as f:
  if fn=='second23':print('key,rad,wideN,cN,cW',file=f,flush=True)
  subprocess.run(['./'+fn],stdin=open('equal23.in'),stdout=f,check=True)
