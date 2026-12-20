#define main search_program
#include "solve.cpp"
#undef main
int main(){
 int n,m,h,k,kind;string key;
 cout<<"key,n,hn,hw,total\n";
 while(cin>>key>>kind>>n>>m>>k>>h){
  V p(n),D(k),g(1<<n);for(auto&j:p)cin>>j;for(auto&d:D)cin>>d;
  for(int j=0;j<m;j++){int x,w;cin>>x>>w;g[x]+=w;}
  auto a=C::now();V f=g;
  for(int j=0;j<n;j++)for(int s=0;s<(1<<n);s++)if(s>>j&1)f[s]+=f[s^(1<<j)];
  Solver v(p,D,f);int hn=v.lead(0,0),hw=v.lead(0,1);
  cout<<key<<","<<n<<","<<hn<<","<<hw<<","<<elapsed(a)<<endl;
 }
}
