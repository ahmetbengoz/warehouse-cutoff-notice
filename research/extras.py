import pandas as pd,subprocess
from pathlib import Path
import milp,sys
def select():
 z=pd.read_csv('warehouse.csv');z=z[z.key.str.startswith('A') & (z.N>z.W)].copy()
 z['id']=z.key.str.split('_').str[0]
 return z.set_index('key')
if __name__=='__main__':
 z=select()
 if sys.argv[1]=='target':
  a=z[(z.n<=6)&(z.K<=5)].drop_duplicates('id').groupby('n').head(6)
  Path('target.in').write_text(''.join(l for l in open('warehouse.in') if l.split()[0] in a.index))
  milp.write('target.csv',milp.scenario('target.in'))
 else:
  rows=[]
  lookup=z.to_dict('index')
  for l in open('warehouse.in'):
   key=l.split()[0]
   if key in lookup:
    x=lookup[key]
    rows.append(str(x['N'])+' '+str(x['W'])+' '+l)
  Path('tie.csv').write_text(subprocess.check_output(['./tie'],input=''.join(rows),text=True))
