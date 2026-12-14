"""Enumerate nonanticipative policies by grouping complete permutations by started prefix."""
import itertools as it,subprocess,csv,io,random,os,tempfile,pathlib
rng=random.Random(741)
program=pathlib.Path.cwd()
def brute(p,orders,h):
    n=len(p);T=sum(p);paths=list(it.permutations(range(n)))
    worst=[0]*len(paths)
    times=[[0]+list(it.accumulate(p[j] for j in path)) for path in paths]
    ends=[[max(ts[path.index(j)+1] for j in e) for e in orders] for path,ts in zip(paths,times)]
    for t in range(1,T+1):
        keys=[path[:sum(x<t-h for x in ts[:-1])] for path,ts in zip(paths,times)]
        best={}
        for key,row in zip(keys,ends):best[key]=max(best.get(key,0),sum(v<=t for v in row))
        opt=max(best.values())
        worst=[max(x,opt-best[key]) for x,key in zip(worst,keys)]
    return min(worst)
data=[];expected=[]
for n in range(2,7):
 for trial in range(8):
    p=[rng.randint(4,13) for _ in range(n)]
    orders=[[rng.randrange(n)] for _ in range(8)]
    if trial%2:orders+=[[j,j+1] for j in range(n-1)]
    else:orders+=[sorted(rng.sample(range(n),rng.randint(2,n)))]
    data.append(' '.join(map(str,[len(data),0,n,len(orders),*p,*(v for e in orders for v in (len(e),*e))])))
    expected.append([brute(p,orders,h) for h in (0,10)])
with tempfile.TemporaryDirectory() as tmp:
 def run(name):
    result=subprocess.check_output([program/name],input='\n'.join(data)+'\n',text=True,cwd=tmp,env=dict(os.environ,OMP_NUM_THREADS='1'))
    return list(csv.DictReader(io.StringIO(result)))
 x=run('exact');y=run('frontier')
 assert len(x)==40 and len(y)==80
 for i,(r0,r10) in enumerate(expected):
    assert [int(x[i][col]) for col in ['fixed','adaptive']]==[r0,r10]
    for j in range(2):
        r=y[2*i+j]
        assert int(r['lower'])==int(r['upper'])==expected[i][j]
print('40 manifests, 80 permutation optima matched by both algorithms')
