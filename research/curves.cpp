#define main search_program
#include "solve.cpp"
#undef main
int main(){
 string key;int kind,n,m,k,h;
 cout<<"key,h,N,W\n";
 while(cin>>key>>kind>>n>>m>>k>>h){
  V p(n),D(k),f(1<<n);for(auto&j:p)cin>>j;for(auto&d:D)cin>>d;
  for(int j=0;j<m;j++){int x,w;cin>>x>>w;f[x]+=w;}
  if(kind!=2||h!=5)continue;
  for(int j=0;j<n;j++)for(int a=0;a<(1<<n);a++)if(a>>j&1)f[a]+=f[a^(1<<j)];
  Solver v(p,D,f);int a=v.F[v.L],b=a;
  for(int u=0;u<=v.L;u++){
   a=v.opt(u,0,a);b=v.opt(u,1,min(a,b));
   cout<<key<<","<<u<<","<<a<<","<<b<<"\n";
   if(a==0)break;
  }
  assert(a==0);
 }
}
