"""Descriptive within-batch contrasts with identical duration multisets."""
import pandas as pd
rows=[]
for sample in ['daily','retail']:
    df=pd.concat([pd.read_csv(sample+suffix+'.csv',dtype={'durations':str}) for suffix in ['_notice','_matched']])
    ref=df[df['mode']==1].set_index('id')
    for mode in [1,5,6]:
        a=df[df['mode']==mode].set_index('id')
        assert a.index.equals(ref.index) and a.orders.equals(ref.orders)
        assert a['T'].eq(39).all()
        assert a.durations.map(sorted).equals(ref.durations.map(sorted))
        assert (a.h0>=a.hB1).all() and (a.hB1>=a.hB2).all()
        assert ((a.buffer<=2)==(a.hB2==0)).all()
        rows.append(dict(sample=sample,mode=mode,n=len(a),loss=a.minimax.mean(),
                         mean_percent=(100*a.minimax/a.orders).mean(),notice=a.h0.mean(),
                         buffer=a.buffer.mean(),notice_B1=a.hB1.mean(),notice_B2=a.hB2.mean(),
                         below_mode1=(a.minimax<ref.minimax).sum(),above_mode1=(a.minimax>ref.minimax).sum()))
result=pd.DataFrame(rows).round(4)
print(result.to_string(index=False))
result.to_csv('matched_summary.csv',index=False)
