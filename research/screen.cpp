#define main search_program
#include "solve.cpp"
#undef main
int main(){
 int n,m,h,k,kind;string key;
 cout<<"key,rep,arm,n,T,N,W,reason,build,Ntime,qtime,Wtime,all,calls,visits\n";
 while(cin>>key>>kind>>n>>m>>k>>h){
  V p(n),D(k),g(1<<n);for(auto&j:p)cin>>j;for(auto&d:D)cin>>d;
  for(int j=0;j<m;j++){int x,w;cin>>x>>w;g[x]+=w;}
  if(kind!=2)continue;
  int answer=-1;
  for(int rep=0;rep<3;rep++)for(int r=0;r<3;r++){
   int arm=(r+rep)%3;auto t0=C::now();V f=g;int reason=0;
   if(arm){
    if(D.back()-D.front()+1==k)reason=1;
    else if(h<*min_element(p.begin(),p.end()))reason=2;
   }
   for(int j=0;j<n;j++)for(int s=0;s<(1<<n);s++)if(s>>j&1)f[s]+=f[s^(1<<j)];
   Solver v(p,D,f);double build=elapsed(t0);
   auto a=C::now();int N=v.opt(h,0,v.F[v.L]);double nt=elapsed(a);
   if(arm&&!reason&&N==0)reason=4;
   double qt=0;
   if(arm==2&&!reason){
    a=C::now();if(!v.delta(h,N-1))reason=5;qt=elapsed(a);
   }
   a=C::now();int W=reason?N:v.opt(h,1,N);double wt=elapsed(a),total=elapsed(t0);
   if(answer==-1)answer=W;assert(answer==W);
   cout<<key<<","<<rep<<","<<arm<<","<<n<<","<<v.T<<","<<N<<","<<W<<","<<reason<<","<<build<<","<<nt<<","<<qt<<","<<wt<<","<<total<<","<<v.calls<<","<<v.visits<<"\n";
  }
 }
}
