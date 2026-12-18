import pandas as pd,hashlib,sys
from pathlib import Path
sets=dict(warehouse='key N W hn hw q hn1 hw1 q1 TN1 TW1 TN2 TW2 TN3 TW3 TN5 TW5 ON1 OW1 ON2 OW2 ON3 OW3 ON5 OW5',curves='key h N W',synth='key N W hn hw',external='key N W hn hw',mil='key N W',pauses='key kstar',two='name d1 d2 F1 F2 hn hw',tie='key radius LN LW',shocks='key dist cv rep baseN baseW lockedN lockedW knownN knownW',width='n rep b lower upper')
s=''
for file,cols in sets.items():
 d=pd.read_csv(file+'.csv',usecols=cols.split())
 raw=d[cols.split()].astype(str).to_csv(index=False,lineterminator='\n').encode()
 s+=hashlib.sha256(raw).hexdigest()+'  '+file+' '+str(len(d))+'\n'
print(s)
if '--init' in sys.argv:Path('reference/digests.txt').write_text(s)
else:assert s==Path('reference/digests.txt').read_text()
