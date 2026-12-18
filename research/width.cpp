// Specialization of the incidence-frontier DP to a matching with singleton orders.
// The policy solver always sees the original job IDs.
#include <sys/resource.h>
int main(){
 int rep;
 cout<<"n,rep,b,oracle_ms,search_ms,lower,upper,expanded,proposals,rss,calls\n";
 while(cin>>n>>rep){
  H=8;p.resize(n);for(int&x:p)cin>>x;T=accumulate(p.begin(),p.end(),0);
  V v(n),w(n/2);orders.clear();freq.assign(n,0);prevSame.assign(n,-1);price.resize(n);
  for(int j=0;j<n;j++){cin>>v[j];for(int i=0;i<v[j];i++)orders.push_back({j});freq[j]=v[j];}
  for(int j=0;j<n/2;j++){
   cin>>w[j];for(int i=0;i<w[j];i++)orders.push_back({2*j,2*j+1});
   freq[2*j]+=w[j];freq[2*j+1]+=w[j];
  }
  m=orders.size();for(int j=0;j<n;j++)price[j]=1024*p[j]/freq[j];
  D.clear();for(int x=11;x<=T;x+=11)D.push_back(x);L=D.back();
  V ref;
  for(int b:{1,2,4,8,12,16}){
   if(b>n/2||(b>=12&&n>50)||(b==8&&n>100))continue;
   auto start=Clock::now();
   vector<V> dp(1,V(T+1,-1000000));dp[0][0]=0;int t=0;
   for(int a=0;a<n/2;a+=b){
    int end=min(n/2,a+b);
    for(int e=a;e<end;e++){
     int dim=dp.size(),j=2*e;dp.resize(dim*2);
     for(int q=0;q<dim;q++){
      dp[q+dim].assign(T+1,-1000000);
      for(int u=0;u<=t;u++)dp[q+dim][u+p[j]]=dp[q][u]+v[j];
     }t+=p[j];
    }
    for(int e=end-1;e>=a;e--){
     int dim=dp.size()/2,j=2*e+1;
     for(int q=0;q<dim;q++)for(int u=t+p[j];u>=0;u--){
      int val=max(dp[q][u],dp[q+dim][u]);
      if(u>=p[j])val=max(val,max(dp[q][u-p[j]],dp[q+dim][u-p[j]]+w[e])+v[j]);
      dp[q][u]=val;
     }
     dp.resize(dim);t+=p[j];
    }
   }
   F=dp[0];for(int t=1;t<=T;t++)F[t]=max(F[t],F[t-1]);assert(F[T]==m);
   auto mid=Clock::now();
   if(b==1)ref=F;else assert(F==ref);
   if(b==1){
    boundStart=Clock::now();calls=0;
    waitOK=true;smallCase=false;versionCode=0;limit=4000;
    V idx(n);iota(idx.begin(),idx.end(),0);stable_sort(idx.begin(),idx.end(),[](int j,int k){return freq[j]*p[k]>freq[k]*p[j];});
    Plan base;int tt=0;for(int j:idx){base.emplace_back(tt,j);tt+=p[j];}
    high=score(base);low=0;expanded=checks=pruned=skipped=hits=0;
    while(high>low){
     R=(high+low)/2;road.clear();dead.clear();slack=L-(lower_bound(F.begin(),F.end(),F[L]-R)-F.begin());
     int ok=dfs({},0,0,gain({}));if(ok<0)break;
     if(!ok)low=R+1;else {high=score(road);assert(high<=R);}
    }
    ms=chrono::duration<double,milli>(Clock::now()-boundStart).count();
   }
   rusage mem;getrusage(RUSAGE_SELF,&mem);
   cout<<n<<","<<rep<<","<<b<<","<<chrono::duration<double,milli>(mid-start).count()<<","<<ms<<","<<low<<","<<high<<","<<expanded<<","<<checks<<","<<mem.ru_maxrss<<","<<calls<<endl;
  }
 }
}
