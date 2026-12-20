#define main search_program
#include "solve.cpp"
#undef main
int main(){
 int n,m,h,k,kind;string key;
 cout<<"key,X,truth,oracle,search,visits,calls,F,repeat_search\n";
 while(cin>>key>>kind>>n>>m>>k>>h){
  V p(n),D(k),g(1<<n);for(auto&j:p)cin>>j;for(auto&d:D)cin>>d;
  for(int j=0;j<m;j++){int x,w;cin>>x>>w;g[x]+=w;}
  for(char X:string("NIW")){
   auto a=C::now();V f=g;
   for(int j=0;j<n;j++)for(int s=0;s<(1<<n);s++)if(s>>j&1)f[s]+=f[s^(1<<j)];
   Solver v(p,D,f);double oracle=elapsed(a);
   auto run=[&](){
    if(X!='I')return v.opt(h,X=='W',v.F[v.L]);
    auto test=[&](int r){
     v.H=h;v.R=r;
     for(int t=0;t<=max(0,v.L-h);t++){
      auto it=upper_bound(D.begin(),D.end(),t+h);
      if(it!=D.begin()&&v.F[*prev(it)]-v.F[min(h,v.T)]>r)break;
      fill(v.fail.begin(),v.fail.end(),INT_MAX);v.path.clear();
      if(v.dfs(0,t,false))return true;
     }return false;
    };
    int l=0,u=v.F[v.L];while(l<u){int m=(l+u)/2;if(test(m))u=m;else l=m+1;}
    assert(test(l));return l;
   };
   a=C::now();int obj=run();double search=elapsed(a);
   auto calls=v.calls,visits=v.visits;
   a=C::now();assert(run()==obj);double hot=elapsed(a);
   cout<<key<<","<<X<<","<<obj<<","<<oracle<<","<<search<<","<<visits<<","<<calls<<",";
   for(int d:D)cout<<v.F[d]<<" ";
   cout<<","<<hot<<endl;
  }
 }
}
