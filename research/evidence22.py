import pandas as pd,numpy as np
from pathlib import Path
z=pd.read_csv('features.csv').set_index('key')
a=pd.read_csv('cap22.csv')
assert not a.duplicated(['key','radius','cap','policy']).any()
z=z.loc[a.key.unique()]
assert len(z)==1063
R=[]
tie=pd.read_csv('tie.csv').set_index(['key','radius'])
for rad,v in a.groupby('radius'):
 full=v.groupby(['key','policy']).wide.min().unstack()
 for i,c in enumerate('NW'):assert (full.loc[z.index,i]==z['O'+c+str(rad)]).all()
 lookup=v.set_index(['key','policy','cap']).wide.to_dict()
 for i,x in z.iterrows():
  for eps in range(4):
   N=lookup[i,0,x.N+eps];W=lookup[i,1,x.W+eps];C=lookup[i,1,x.N+eps]
   assert C<=N and C<=W
   if x.N>x.W and eps==0:assert [N,W]==tie.loc[(i,rad),['LN','LW']].to_list()
   R.append((i,x.id,rad,x.N>x.W,eps,N,W,C,full.at[i,0],full.at[i,1],N-full.at[i,0],W-full.at[i,1],C-full.at[i,1],N<W,full.at[i,0]<W,C<N))
df=pd.DataFrame(R,columns='key id rad win e N W C RN RW gapN gapW gapC rev vsN common'.split())
df.to_csv('trade.csv',index=False)
print(df.groupby(['win','rad','e']).agg(N=('gapN','mean'),W=('gapW','mean'),common=('gapC','mean'),reverse=('rev','sum'),fail=('vsN','sum'),better=('common','sum'),eq=('gapW',lambda x:sum(x==0))).to_string())
for j in [1,2]:
 v=df[df.win&(df.rad==j)]
 x,y=[v[v.e==i].set_index('key') for i in [0,1]]
 print('radius',j,'original vsN removed,drop,improve,quartiles;cohorts avg failure+any',sum(x.vsN&~y.vsN),(x.W-y.W).mean(),sum(x.W>y.W),(x.W-y.W).quantile([.50,.90,.95,1]).tolist())
 for d in [x,y]:
  print(d.groupby('id').vsN.mean().describe().round(4).to_dict(),d[d.vsN].id.nunique(),d.groupby('id').gapW.mean().mean())
s=pd.read_csv('stress.csv');assert len(s)==96096
s['gain']=s.lockedN-s.lockedW
print(s.groupby(['dist','cv','radius']).gain.agg(['size','mean',lambda a:sum(a<0),lambda a:-a[a<0].mean(),lambda a:-a[a<0].quantile(.05)]).to_string())
q=pd.read_csv('shocks.csv')
print((q.lockedN-q.lockedW).groupby(q.cv).agg(['size','mean',lambda a:sum(a<0),lambda a:-a[a<0].mean(),lambda a:-a[a<0].quantile(.1),lambda a:-a[a<0].quantile(.05)]))
p=pd.read_csv('phases.csv')
p=p.pivot(index=['id','n','step','phase'],columns='wait',values=['lb','ub'])
print('phase',p.index.get_level_values('n').unique().tolist(),(p.lb==p.ub).sum().tolist(),(p.lb[0]>p.ub[1]).sum(),(p.ub[0]==p.lb[1]).sum())
print(p[p.lb[0]>p.ub[1]])
c=pd.read_csv('curves.csv')
f=pd.read_csv('features.csv').query('h==5').set_index('key')
w={l.split()[0]:int(l.split()[3]) for l in open('../extension/waves.txt') if l.split()[1]=='0'}
rows=[]
for frac in [0,.01,.05]:
 cap=(f.id.astype(str).map(w)*frac).astype(int)
 H=[c.loc[c[x]<=c.key.map(cap)].groupby('key').h.min() for x in 'NW'];d=H[0]-H[1]
 print('norm',frac,sum(cap>0),len(d),sum(d>0),d.sum(),d.max())
for name in ['screen','panel']:
 if not Path(name+'.csv').exists():continue
 t=pd.read_csv(name+'.csv')
 if name=='screen' and len(t)==354240:
  print(t.groupby(['arm','rep'])[['build','Ntime','qtime','Wtime','all','calls','visits']].sum())
  print(t[t.rep==0].groupby(['arm','reason']).size())
  ref=pd.read_csv('features.csv').set_index('key')
  assert (ref.loc[t.key,['N','W']].values==t[['N','W']].values).all()
 if name=='panel' and len(t)==129:
  t=t.merge(pd.read_csv('cold.csv'),on=['key','X'],suffixes=['','_c'])
  print(t.groupby('X').agg(status=('status','sum'),solved=('gap',lambda x:sum(x==0)),maxgap=('gap','max'),ontime=('total',lambda x:sum(x<=3)),missing=('inc',lambda x:sum(x==0))))
  print(t[['n','T','k','supports','oracle','asm','search','total','oracle_c','search_c','repeat_search','gap','relative']].quantile([0,.5,.9,.95,1]).T)
  print('cold total',(t.oracle_c+t.search_c).quantile([.5,.9,.95,1]));print('joint',((t.gap==0)&(t.total<=3)).sum(),t.status.value_counts().to_dict())
  print(t.pivot(index='key',columns='X',values='truth').eval('N>W').sum())
