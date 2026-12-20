#include "lex.inc"
// Binary search the least nominal loss under a common wider guarantee.
int main(){
 int n,m,k,h,kind;string id;
 cout<<"key,total,N,I,W,rad,wideN,wideW,cN,cW,pathN,pathW\n";
 while(cin>>id>>kind>>n>>m>>k>>h){
  V p(n),D(k),f(1<<n);for(auto&j:p)cin>>j;for(auto&d:D)cin>>d;
  for(int j=0;j<m;j++){int x,w;cin>>x>>w;f[x]+=w;}
  for(int j=0;j<n;j++)for(int a=0;a<(1<<n);a++)if(a>>j&1)f[a]+=f[a^(1<<j)];
  Lex sol(p,D,f);int N=sol.opt(h,0,sol.F[sol.L]),W=sol.opt(h,1,N);
  auto initial=[&](int r){
   sol.H=h;sol.R=r;
   for(int t=0;t<=max(0,D.back()-h);t++){
    auto u=upper_bound(D.begin(),D.end(),t+h);
    if(u!=D.begin()&&sol.F[*prev(u)]-sol.F[min(h,sol.T)]>r)break;
    fill(sol.fail.begin(),sol.fail.end(),INT_MAX);sol.path.clear();
    if(sol.dfs(0,t,false))return true;
   }
   return false;
  };
  int I=W,top=N;while(I<top){int mid=(I+top)/2;if(initial(mid))top=mid;else I=mid+1;}
  for(int rad:{1,2}){
   set<int> pts;for(int d:D)for(int j=-rad;j<=rad;j++)if(d+j>0&&d+j<=sol.T)pts.insert(d+j);
   sol.d.assign(pts.begin(),pts.end());sol.L=sol.d.back();
   int target=sol.opt(h,0,sol.F[sol.L]),wideW=sol.opt(h,1,target);assert(target>=N&&wideW>=W);
   int high=target;string path[2];int best[2];
   for(int w:{0,1}){
    auto test=[&](int c){
     fill(sol.fail.begin(),sol.fail.end(),INT_MAX);sol.path.clear();sol.goal=sol.F;
     for(int d:sol.d)sol.goal[d]-=binary_search(D.begin(),D.end(),d)?c:target;
     return sol.check(0,0,w);
    };
    int low=w?W:N;
    while(low<high){int mid=(low+high)/2;if(test(mid))high=mid;else low=mid+1;}
    assert(test(low));best[w]=low;
    auto q=sol.finish(sol.path);int nom=0,all=0;
    for(int d:sol.d){int cost=sol.score(q,h,d);if(binary_search(D.begin(),D.end(),d))nom=max(nom,cost);all=max(all,cost);}
    assert(nom==low&&all<=target);for(auto [s,j]:q)path[w]+=to_string(s)+":"+to_string(j)+" ";
   }
   cout<<id<<","<<f.back()<<","<<N<<","<<I<<","<<W<<","<<rad<<","<<target<<","<<wideW<<","<<best[0]<<","<<best[1]<<","<<path[0]<<","<<path[1]<<"\n";
  }
 }
}
