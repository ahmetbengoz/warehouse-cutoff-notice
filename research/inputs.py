"""Public inputs, exact checks of format, physical timing, benchmark construction."""
import numpy as np,zipfile,hashlib,random,re,os,sys,subprocess
from pathlib import Path
from collections import Counter
import pandas as pd
from itertools import combinations
urls=[None,None,"https://codeload.github.com/optframe/instances-sukp/zip/071022d927ada5924ccef87464c7ac98ae93db18","https://raw.githubusercontent.com/dynaroars/npbench/eb5ebad7723dad15f29475329cd31047015ba368/instances/clique/DIMACS_cliques/brock200_1.clq.b","https://raw.githubusercontent.com/dynaroars/npbench/eb5ebad7723dad15f29475329cd31047015ba368/instances/clique/DIMACS_cliques/hamming6-2.clq.b","https://raw.githubusercontent.com/dynaroars/npbench/eb5ebad7723dad15f29475329cd31047015ba368/instances/clique/DIMACS_cliques/johnson8-2-4.clq.b","https://raw.githubusercontent.com/dynaroars/npbench/eb5ebad7723dad15f29475329cd31047015ba368/instances/clique/DIMACS_cliques/p_hat300-1.clq.b","https://raw.githubusercontent.com/dynaroars/npbench/eb5ebad7723dad15f29475329cd31047015ba368/instances/clique/DIMACS_cliques/C125.9.clq.b","https://raw.githubusercontent.com/dynaroars/npbench/eb5ebad7723dad15f29475329cd31047015ba368/instances/clique/DIMACS_cliques/c-fat200-1.clq.b"]
def get(i):
 f=Path('data/f'+str(i))
 if not f.exists():subprocess.run(['curl','-fsSL',urls[i],'-o',str(f)],check=True)
 return f
def sukp():
 z=zipfile.ZipFile(get(2))
 members=[k for k in sorted(z.namelist()) if re.search('/sukp[0-9]+_',k)]
 assert len(members)==30
 digest=hashlib.sha256(b''.join(k.split('/',1)[1].encode()+b'\0'+hashlib.sha256(z.read(k)).digest() for k in members)).hexdigest()
 assert digest=='03b7c2a0f88caa1ef88ca2941ff7c439fd5df9d4b33bdf7dc4c0d99aba601f70'
 for k in members:
  if not re.search('/sukp[0-9]+_',k):continue
  rows=z.read(k).decode().splitlines();m,n,e,c=map(int,rows[0].split())
  w=list(map(int,rows[1].split()));p=list(map(int,rows[2].split()));E=[set() for _ in w]
  assert len(w)==m and len(p)==n and len(rows)==3+e
  for x in rows[3:]:
   i,j=map(int,x.split());E[i].add(j)
  assert sum(map(len,E))==e and all(max(x,default=-1)<n for x in E)
  yield Path(k).stem,p,E,w,c
def graph(i):
 f=get(i).open('rb');h=f.read(int(f.readline()));n,m=map(int,h.split()[-2:])
 E=[]
 for j in range(n):
  a=f.read(1+j//8)
  for k in range(j):
   if a[k//8]&(128>>(k%8)):E.append({j,k})
 assert len(E)==m,(n,m,len(E))
 return urls[i].split('/')[-1].split('.clq')[0],n,E
def warehouse():
 for line in open('../extension/waves.txt'):
  i,m,n,o,*r=map(int,line.split());p=r[:n];it=iter(r[n:])
  E=[set(next(it) for j in range(k)) for k in it]
  if 3<=n<=12:yield i,m,p,E
def rawtimes():
 # Use the verified record parser and capture unrounded wave seconds.
 root=Path.cwd()
 os.chdir('../extension')
 try:
  ctx={'record':{}}
  code=Path('manifests.py').read_text().replace('  for mode in [0,1]:','  for mode in [0,1]:\n   record[i,mode]=[base[x]+(120*route[x]/med if mode else 0) for x in jobs]')
  exec(code,ctx)
  z=ctx['z']
  readme=z.read(next(x for x in z.namelist() if x.endswith('README.txt'))).decode(errors='replace')
  print(ctx['b'].columns.tolist(),readme.split('6. Picking_Wave.csv:')[1][:700])
  pd.DataFrame([[i,m,*vals] for (i,m),vals in ctx['record'].items() if 3<=len(vals)<=12]).to_csv(root/'seconds.csv',header=False,index=False)
 finally:os.chdir(root)
def line(key,p,E,w,d,h,kind=0):
 assert d and min(p)>0 and max(p)<100000 and len(p)<=20
 assert len(w)==len(E) and all(E)
 masks=Counter()
 for s,v in zip(E,w):masks[sum(1<<j for j in s)]+=v
 return ' '.join(map(str,[key,kind,len(p),len(masks),len(d),h,*p,*d,*(x for e in sorted(masks.items()) for x in e)]))
def synth():
 rng=np.random.default_rng(63291)
 for rep in range(600):
  n=[5,8,10,12,14][rep%5];cv=float(rng.choice([0,.25,.5,1.]))
  p=[max(1,int(round(x))) for x in (rng.gamma(1/cv**2,6*cv**2,n) if cv else np.full(n,6))]
  T=sum(p);k=min(T,int(rng.choice([2,3,5,10,20])));h=round(np.median(p)*float(rng.choice([0,.25,.5,1,2,4])))
  style=str(rng.choice(['grid','random','cluster']))
  if style=='grid':d=[T*i//k for i in range(1,k+1)]
  else:
   weights=np.ones(T)
   if style=='cluster':weights=.001+np.exp(-((np.linspace(0,1,T)[:,None]-[.3,.75])**2/.005)).sum(1)
   d=sorted(rng.choice(np.arange(1,T+1),k,p=weights/weights.sum(),replace=False).tolist())
  weight=str(rng.choice(['unit','mixed','tail']));w={'unit':[1]*(4*n),'mixed':rng.integers(1,11,4*n).tolist(),'tail':np.minimum(100,1+rng.pareto(1.4,4*n)).astype(int).tolist()}[weight]
  share=float(rng.choice([.1,.25,.5,.75,1.]));size=int(rng.choice([2,3,5]))
  singles=rng.integers(0,n,4*n).tolist()
  for topo in ['additive','random','cluster','hub']:
   E=[]
   for j,a in enumerate(singles):
    group=list(range(n))
    if topo=='additive' or j>=round(4*n*share):E.append({a});continue
    if topo=='cluster':
     low=(a//max(size,n//2))*max(size,n//2);group=list(range(min(low,n-size),min(n,low+max(size,n//2))))
    b=0 if topo=='hub' else a
    group.remove(b)
    E.append({b,*rng.choice(group,size-1,replace=False).tolist()})
   key=f'S{rep}_{topo}_{style}_{weight}_{size}_{share}_{cv}'
   yield line(key,p,E,w,d,h,1)
def external():
 r=random.Random(1376)
 for name,p,E,w,c in sukp():
  for rep in range(3):
   js=r.sample(range(len(p)),12);q=[p[j] for j in js];rho=c/sum(p)
   pairs=[({k for k,j in enumerate(js) if j in e},v) for e,v in zip(E,w) if e.intersection(js)]
   D=sorted(set(max(1,round(sum(q)*rho*f)) for f in (.35,.55,.75,1)))
   yield line(name+'-'+str(rep),q,[e for e,v in pairs],[v for e,v in pairs],D,round(np.median(q)),1)
 for i in [3,4,5,6,8]:
  name,n,E=graph(i)
  for rep in range(10):
   js=r.sample(range(n),14);ids={j:k for k,j in enumerate(js)}
   edges=[{ids[j] for j in e} for e in E if e<=set(js)]
   for typ in [0,1]:
    p=[1]*14 if not typ else [r.randint(2,9) for j in js]
    yield line(f'G{name}_{rep}_{typ}',p,edges,[1]*len(edges),[round(sum(p)*v/10) for v in (2,4,6,8)],round(np.median(p)),1)
def warehouse_rows():
 times={(int(i),int(m)):[x for x in v if np.isfinite(x)] for i,m,*v in pd.read_csv('seconds.csv',header=None).values}
 for i,m,p,E in warehouse():
  v=np.array(times[i,m]);assert list(np.ceil(v/60))==p
  for step in (5,10,15):
   for off in range(1,step+1):
    for h in [5,10]:
     d=list(range(off,sum(p)+1,step))
     yield line(f'A{i}_{m}_{step}_{off}_{h}',p,E,[1]*len(E),d,h,2)
     for dt in [1,5,15,30]:
      yield line(f'Q{i}_{m}_{step}_{off}_{h}_{dt}',(np.ceil(v/dt)*dt).astype(int).tolist(),E,[1]*len(E),[x*60 for x in d],h*60,0)
def mil():
 rng=random.Random(75)
 for k in range(90):
  n=[5,7,9][k%3];p=[rng.randint(1,5) for j in range(n)];T=sum(p)
  D=sorted(rng.sample(range(1,T+1),[2,3,5][(k//3)%3]))
  E=[set(rng.sample(range(n),rng.randint(1,3))) for j in range(3*n)]
  yield line('M'+str(k),p,E,[rng.randint(1,6) for e in E],D,rng.randint(1,6),3)
if __name__=='__main__':
 Path('data').mkdir(exist_ok=True)
 rawtimes()
 for name,fn in [('mil',mil),('synth',synth),('warehouse',warehouse_rows),('external',external)]:
  with open(name+'.in','w') as f:
   for row in fn():print(row,file=f)
