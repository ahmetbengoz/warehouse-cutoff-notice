from pathlib import Path
import pandas as pd, subprocess
def make():
 z=pd.read_csv('features.csv').set_index('key')
 b=z[z.N==z.W].groupby('id').sample(n=1,random_state=20261220)
 q=pd.concat([z[z.N>z.W],b])
 assert len(q)==1063
 with open('cap22.csv','w') as f:
  lines=[str(q.at[x,'N'])+' '+str(q.at[x,'W'])+' '+l for l in open('warehouse.in') if (x:=l.split()[0]) in q.index]
  subprocess.run(['./frontier22'],input=''.join(lines),text=True,stdout=f,check=True)
if __name__=='__main__':make()
