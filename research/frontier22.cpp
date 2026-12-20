#include "lex.inc"
// A single cap for every original date, a second cap for the entire wider set.
int main(){
 int N,W,n,m,h,k,kind;string key;
 cout<<"key,radius,policy,cap,nominal,wide,plan\n";
 while(cin>>N>>W>>key>>kind>>n>>m>>k>>h){
  V p(n),D(k),f(1<<n);for(auto&j:p)cin>>j;for(auto&d:D)cin>>d;
  for(int j=0;j<m;j++){int x,w;cin>>x>>w;f[x]+=w;}
  for(int j=0;j<n;j++)for(int a=0;a<(1<<n);a++)if(a>>j&1)f[a]+=f[a^(1<<j)];
  Lex sol(p,D,f);sol.H=h;
  for(int rad:{1,2}){
   set<int> pts;for(int d:D)for(int i=-rad;i<=rad;i++)if(d+i>0&&d+i<=sol.T)pts.insert(d+i);
   sol.d.assign(pts.begin(),pts.end());sol.L=sol.d.back();
   map<int,int> nval;
   for(int w:{0,1}){
    int base=w?W:N;set<int> caps={sol.F[sol.L]};
    for(int e=0;e<=3;e++){caps.insert(base+e);caps.insert(N+e);}
    int hi=sol.F[sol.L];
    for(int cap:caps){
     auto test=[&](int u){
      sol.path.clear();fill(sol.fail.begin(),sol.fail.end(),INT_MAX);
      sol.goal=sol.F;
      for(int x:sol.d)sol.goal[x]-=binary_search(D.begin(),D.end(),x)?min(cap,u):u;
      return sol.check(0,0,w);
     };
     int lo=base;
     while(lo<hi){int x=(lo+hi)/2;if(test(x))hi=x;else lo=x+1;}
     assert(test(lo));Plan q=sol.finish(sol.path);
     int first=0,all=0;
     for(int x:sol.d){int v=sol.score(q,h,x);all=max(all,v);if(binary_search(D.begin(),D.end(),x))first=max(first,v);}
     assert(first>=base&&first<=cap&&all==lo);
     if(!w)nval[cap]=lo;else if(nval.count(cap))assert(lo<=nval[cap]);
     cout<<key<<","<<rad<<","<<w<<","<<cap<<","<<first<<","<<all<<",";
     for(auto [s,j]:q)cout<<s<<":"<<j<<" ";cout<<'\n';
    }
   }
  }
 }
}
