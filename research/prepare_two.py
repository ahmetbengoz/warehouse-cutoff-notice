"""Lossless reduction for the early two-deadline calendars, for offline use."""
from inputs import sukp
from pathlib import Path
import json
records=[]
for name,p,E,w,c in sukp():
 rank=sorted((sum(p[j] for j in e),sorted(e),v) for e,v in zip(E,w))
 early=[(s,v) for cost,s,v in rank if cost<=rank[24][0]]
 records.append([name,p,[e for e,w in early],[w for e,w in early],c])
Path("early.json").write_text(json.dumps(records))
