#define main search_program
#include "solve.cpp"
#undef main
struct Lex:Solver{
 using Solver::Solver;
 V goal;
 bool check(int a,int t,bool w){
  if(t+H>=L)return true;
  if(fail[a]<=t)return false;
  auto it0=upper_bound(d.begin(),d.end(),t+H);
  for(int j:rank)if(!(a>>j&1)){
   int s=t,b=a|(1<<j);auto it=it0;
   while(true){
    int u=s+p[j],bad=0;bool ok=true;
    for(;it!=d.end()&&*it<=s+H;it++)if(goal[*it]>val(a,H)){ok=false;break;}
    if(!ok)break;
    for(auto k=it;k!=d.end()&&*k<=u+H;k++)
     if(goal[*k]>(*k<u?f[a]:val(b,*k-u))){bad=*k;break;}
    if(!bad){
     path.emplace_back(s,j);
     if(check(b,u,w))return true;
     path.pop_back();break;
    }
    if(!w)break;
    s=bad-H;
   }
  }
  fail[a]=t;return false;
 }
 int robust(const V& nominal,int r,int h,bool w){
  H=h;
  auto test=[&](int extra){
   path.clear();fill(fail.begin(),fail.end(),INT_MAX);
   goal=F;for(int x:d)goal[x]-=binary_search(nominal.begin(),nominal.end(),x)?r:extra;
   return check(0,0,w);
  };
  int lo=r,hi=F[L];
  while(lo<hi){int m=(lo+hi)/2;if(test(m))hi=m;else lo=m+1;}
  assert(test(lo));Plan q=finish(path);
  int first=0,all=0;
  for(int x:d){int v=score(q,h,x);all=max(all,v);if(binary_search(nominal.begin(),nominal.end(),x))first=max(first,v);}
  assert(first==r&&all==lo);return lo;
 }
};
int main(){
 int N,W,n,m,h,k,kind;string key;
 cout<<"key,radius,LN,LW,planN,planW\n";
 while(cin>>N>>W>>key>>kind>>n>>m>>k>>h){
  V p(n),D(k),f(1<<n);for(auto&j:p)cin>>j;for(auto&d:D)cin>>d;
  for(int j=0;j<m;j++){int x,w;cin>>x>>w;f[x]+=w;}
  for(int j=0;j<n;j++)for(int a=0;a<(1<<n);a++)if(a>>j&1)f[a]+=f[a^(1<<j)];
  Lex sol(p,D,f);
  for(int rad:{1,2,3,5}){
   set<int> pts;for(int d:D)for(int i=-rad;i<=rad;i++)if(d+i>0&&d+i<=sol.T)pts.insert(d+i);
   sol.d.assign(pts.begin(),pts.end());sol.L=sol.d.back();
   int x=sol.robust(D,N,h,false);Plan pn=sol.finish(sol.path);
   int y=sol.robust(D,W,h,true);Plan pw=sol.finish(sol.path);
   cout<<key<<","<<rad<<","<<x<<","<<y;
   for(auto&q:{pn,pw}){cout<<",";for(auto [s,j]:q)cout<<s<<":"<<j<<" ";}
   cout<<"\n";
  }
 }
}
