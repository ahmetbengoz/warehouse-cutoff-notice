"""Restrict the original edge test to two nominal deadline windows. No buffer."""
from pathlib import Path
import subprocess as sp
src=Path('../notice.cpp').read_text()
assert 'for(int scenario:{0,1,2,5,-1,-2})' in src
src=src.replace('for(int scenario:{0,1,2,5,-1,-2}){','for(int scenario:{0,1,2}){\n  int low=scenario==0?0:scenario==1?(T+1)/2:(3*T+3)/4;')
src=src.replace('int tol=max(scenario,0)','int tol=0').replace('~below(c[s])','~below(max(low,c[s]))').replace('if(end<c[s])','if(end<c[s] && low<c[s])')
src=src.replace('h1,h2,h5,hB1,hB2','half,quarter')
Path('restricted.cpp').write_text(src)
sp.run(['g++','-std=c++17','-O3','-fopenmp','restricted.cpp','-o','restricted'],check=True)
import pandas as pd
out=[]
for sample,path in [('daily','cases'),('retail','retail')]:
 for mode in [1,5]:
  with open('../'+path+'.txt') as f,open('window_temp.csv','w') as g:
   sp.run(['./restricted','20','1',str(mode)],stdin=f,stdout=g,check=True)
  d=pd.read_csv('window_temp.csv')
  ref=pd.read_csv('../'+sample+('_notice' if mode==1 else '_matched')+'.csv')
  assert (ref[ref['mode']==mode].h0.values==d.h0.values).all()
  assert (d.quarter<=d.half).all() and (d.half<=d.h0).all()
  d['sample']=sample
  out.append(d[['sample','id','mode','h0','half','quarter']])
z=pd.concat(out)
z.to_csv('restricted.csv',index=False)
print(z.groupby(['sample','mode'])[['h0','half','quarter']].agg(['mean','max']).round(3))
