#define main search_program
#include "solve.cpp"
#undef main
int deployed(Solver& nom,Solver& real,Plan&plan,int h,int d){
 int a=0,t=0,clock=0,signal=max(0,d-h);
 for(auto [s,j]:plan){
  int start=(s>clock?max(s,t):t);
  if(start>=signal)break;
  clock=s+nom.p[j];t=start+real.p[j];if(t>d)return real.F[d]-nom.f[a];
  a|=1<<j;
 }
 t=max(t,signal);int b=0;
 for(int u=nom.z^a;;u=(u-1)&(nom.z^a)){
  if(nom.c[u]<=d-t&&nom.f[a|u]>nom.f[a|b])b=u;
  if(u==0)break;
 }
 for(int z:{1,0})for(int j=0;j<nom.n;j++)if(!(a>>j&1)&&(b>>j&1)==z){
  t+=real.p[j];if(t>d)return real.F[d]-nom.f[a];a|=1<<j;
 }
 return real.F[d]-nom.f[a];
}
int main(){
 string key;int kind,n,m,k,h,runs;
 cout<<"key,dist,cv,rep,baseN,baseW,lockedN,lockedW,knownN,knownW\n";
 while(cin>>key>>kind>>n>>m>>k>>h){
  V p(n),D(k),f(1<<n);for(auto&j:p)cin>>j;for(auto&d:D)cin>>d;
  for(int j=0;j<m;j++){int x,w;cin>>x>>w;f[x]+=w;}
  for(int j=0;j<n;j++)for(int a=0;a<(1<<n);a++)if(a>>j&1)f[a]+=f[a^(1<<j)];
  Solver v(p,D,f);int N=v.opt(h,0,v.F[v.L]);Plan pn=v.finish(v.path);
  int W=v.opt(h,1,v.F[v.L]);Plan pw=W==N?pn:v.finish(v.path);
  cin>>runs;
  for(int u=0;u<=runs;u++){
   V q=p;int dist=0,cv=0,rep=0;
   if(u){cin>>dist>>cv>>rep;for(int &x:q)cin>>x;}
   Solver real(q,D,f);int a=0,b=0;
   for(int d:D){a=max(a,deployed(v,real,pn,h,d));b=max(b,deployed(v,real,pw,h,d));}
   int x=real.opt(h,0,real.F[real.L]),y=real.opt(h,1,real.F[real.L]);
   assert(a>=x&&b>=y&&x>=y);if(!u)assert(a==N&&b==W);
   cout<<key<<","<<dist<<","<<cv<<","<<rep<<","<<N<<","<<W<<","<<a<<","<<b<<","<<x<<","<<y<<"\n";
  }
 }
}
