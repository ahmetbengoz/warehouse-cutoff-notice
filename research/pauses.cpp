#define main search_program
#include "solve.cpp"
#undef main
int main(){
 string key;int kind,n,m,k,h,r;
 cout<<"key,kstar\n";
 while(cin>>r>>key>>kind>>n>>m>>k>>h){
  V p(n),D(k),f(1<<n);for(auto&j:p)cin>>j;for(auto&d:D)cin>>d;
  for(int j=0;j<m;j++){int x,w;cin>>x>>w;f[x]+=w;}
  for(int j=0;j<n;j++)for(int a=0;a<(1<<n);a++)if(a>>j&1)f[a]+=f[a^(1<<j)];
  Solver v(p,D,f);map<tuple<int,int,int>,int> dp;
  function<int(int,int,bool)> opt=[&](int a,int t,bool hold){
   if(t+h>=v.L||v.f[a]+r>=v.F[v.L])return 0;
   auto key=make_tuple(a,t,hold);if(dp.count(key))return dp[key];
   int best=999;
   auto first=upper_bound(D.begin(),D.end(),t+h);
   for(int j:v.rank)if(!(a>>j&1)){
    int b=a|(1<<j),u=t+p[j];bool ok=true;
    for(auto it=first;it!=D.end()&&*it<=u+h;it++)
     if(v.F[*it]-(*it<u?v.f[a]:v.val(b,*it-u))>r){ok=false;break;}
    if(ok)best=min(best,opt(b,u,false));
    if(!best)break;
   }
   if(best&&(*first!=t+h+1||v.F[*first]-v.val(a,h)<=r))
    best=min(best,int(!hold&&a!=0)+opt(a,t+1,true));
   return dp[key]=best;
  };
  int z=opt(0,0,false);assert(z<=max(0,k-2));cout<<key<<","<<z<<"\n";
 }
}
