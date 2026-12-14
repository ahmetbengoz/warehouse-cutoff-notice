import pandas as pd
out=[]
for sample,base in [('daily','pilot'),('retail','retail')]:
 d=pd.read_csv(sample+'_notice.csv')
 ref=pd.read_csv(base+'.csv')
 assert len(d)==5*len(ref)
 for col in ['minimax','h0','h1','h2','h5']:
  assert (d[d['mode']==0][col].values==ref[col].values).all()
 assert ((d.buffer==0)==(d.h0==0)).all()
 assert (d.h0>=d.hB1).all() and (d.hB1>=d.hB2).all()
 assert ((d.buffer<=1)==(d.hB1==0)).all() and ((d.buffer<=2)==(d.hB2==0)).all()
 print(sample,ref.orders.sum(),ref[['frequency','greedy','sum_policy_max','minimax']].mean())
 for mode,a in d.groupby('mode'):
  out.append(dict(sample=sample,mode=mode,n=len(a),T=a['T'].mean(),loss=a.minimax.mean(),pct=(100*a.minimax/a.orders).mean(),notice=a.h0.mean(),hmax=a.h0.max(),buffer=a.buffer.mean(),bmax=a.buffer.max(),hB1=a.hB1.mean(),hB2=a.hB2.mean(),h5=a.h5.mean(),nested=sum(a.h0==0)))
 if sample=='daily':
  single=pd.read_csv('single_notice.csv')
  for mode,a in single.groupby('mode'):
   print('single dates only',mode,a[['minimax','h0','buffer']].mean().to_dict())
a=pd.DataFrame(out).round(4)
print(a.to_string(index=False))
a.to_csv('summary.csv',index=False)
