// General weighted subset solver. A row is independent of every other row.
#include <bits/stdc++.h>
#include <sys/resource.h>
using namespace std;
using V=vector<int>;using Plan=vector<pair<int,int>>;using C=chrono::steady_clock;
double elapsed(C::time_point t){return chrono::duration<double>(C::now()-t).count();}
struct Solver{
 int n,z,H,R,L,T;V p,d,f,c,F,bycost,prior,rank,fail;Plan path;
 long long visits=0,calls=0;
 vector<vector<pair<int,int>>> memo;
 Solver(V times,V deadlines,V scores):n(times.size()),z((1<<n)-1),p(times),d(deadlines),f(scores){
  L=d.back();T=accumulate(p.begin(),p.end(),0);c.resize(z+1);F.resize(max(T,L)+1);prior.assign(T+1,0);fail.resize(z+1);memo.resize(z+1);
  for(int a=1;a<=z;a++){c[a]=c[a&(a-1)]+p[__builtin_ctz(a)];F[c[a]]=max(F[c[a]],f[a]);prior[c[a]]=c[a];}
  for(int i=1;i<=max(T,L);i++){F[i]=max(F[i],F[i-1]);if(i<=T)prior[i]=max(prior[i],prior[i-1]);}
  rank.resize(n);iota(rank.begin(),rank.end(),0);
  stable_sort(rank.begin(),rank.end(),[&](int i,int j){return 1LL*(f[z]-f[z^(1<<i)])*p[j]>1LL*(f[z]-f[z^(1<<j)])*p[i];});
 }
 int val(int a,int time){
  ++calls;if(time>=T-c[a])return f[z];if(!time)return f[a];if(!a)return F[time];
  auto& v=memo[a];
  if(v.empty()){
   int rem=z^a;
   for(int b=rem;;b=(b-1)&rem){if(f[a|b]>f[a]||!b)v.emplace_back(c[b],f[a|b]);if(!b)break;}
   sort(v.begin(),v.end());int i=0;
   for(auto x:v)if(!i||x.second>v[i-1].second)v[i++]=x;
   v.resize(i);
  }
  return prev(upper_bound(v.begin(),v.end(),make_pair(time,INT_MAX)))->second;
 }
 bool dfs(int a,int t,bool w){
  if(t+H>=L||f[a]+R>=F[L])return true;
  if(fail[a]<=t)return false;
  visits++;
  for(int j:rank)if(!(a>>j&1)){
   int s=t,b=a|(1<<j);
   while(true){
    int u=s+p[j],bad=0;auto it=upper_bound(d.begin(),d.end(),s+H);
    if(s>t&&F[*prev(it)]-val(a,H)>R)break;
    for(;it!=d.end()&&*it<=u+H;it++)
     if(F[*it]-(*it<u?f[a]:val(b,*it-u))>R){bad=*it;break;}
    if(!bad){
     path.emplace_back(s,j);
     if(dfs(b,u,w))return true;
     path.pop_back();break;
    }
    if(!w)break;
    s=bad-H;
   }
  }
  fail[a]=t;return false;
 }
 bool can(int h,int r,bool w){
  R=r;H=h;path.clear();fill(fail.begin(),fail.end(),INT_MAX);
  return dfs(0,0,w);
 }
 int opt(int h,bool w,int upper){
  int lo=0,hi=upper;
  while(lo<hi){int m=(lo+hi)/2;if(can(h,m,w))hi=m;else lo=m+1;}
  bool ok=can(h,lo,w);assert(ok);return lo;
 }
 int lead(int r,bool w){
  int l=0,u=L;
  while(l<u){int m=(l+u)/2;if(can(m,r,w))u=m;else l=m+1;}
  return l;
 }
 // Threshold dependent refinement of the gap bound.
 int delta(int h,int r){
  int slack=L-(lower_bound(F.begin(),F.end(),F[L]-r)-F.begin()),ans=0;
  for(int x:d)if(x>h&&F[x]>r){
   int g=0,prev=x;
   for(int u:d)if(u>x){g=max(g,min(u-1,x+slack)-prev);prev=u;if(u>x+slack)break;}
   for(int s=max(0,x-h-g);s<x-h&&s<=T;s++)if(prior[s]==s){ans=max(ans,x-h-s);break;}
  }
  return ans;
 }
 int cap(int h,int r){ // compressed common-path bound, using idle budget and residual completion
  int S=L-(lower_bound(F.begin(),F.end(),F[L]-r)-F.begin()),b=0;
  for(int a=0;a<=z;a++)for(int x:d)if(x>h&&c[a]<=x&&c[a]>=x-h-S)
   b=max(b,val(a,min(h,x-c[a]))-f[a]);
  return b;
 }
 // Unlisted jobs are appended immediately in index order.
 Plan finish(Plan q){
  int t=0,a=0;
  for(auto [s,j]:q){assert(s>=t&&!(a>>j&1));t=s+p[j];a|=1<<j;}
  for(int j=0;j<n;j++)if(!(a>>j&1)){q.emplace_back(t,j);t+=p[j];}
  return q;
 }
 int score(const Plan&q,int h,int x){
  int t=0,a=0;
  for(auto [s,j]:q){
   if(s>=x-h)break;
   t=s+p[j];if(t>x)return F[x]-f[a];
   a|=1<<j;
  }
  return F[x]-val(a,x-max({t,0,x-h}));
 }
};
int main(){
 string key;int kind,n,m,k,h;
 cout<<"key,n,h,K,g,N,W,B,U,oracle,Ntime,Wtime,visits,calls,rss,screen,hn,hw,q,hn1,hw1,q1,planN,planW";
 for(int v:{1,2,3,5})cout<<",TN"<<v<<",TW"<<v<<",ON"<<v<<",OW"<<v<<",EN"<<v<<",EW"<<v;
 cout<<"\n";
 while(cin>>key>>kind>>n>>m>>k>>h){
  V p(n),D(k),f(1<<n);for(auto&j:p)cin>>j;for(auto&d:D)cin>>d;
  for(int j=0;j<m;j++){int x,w;cin>>x>>w;f[x]+=w;}
  auto begin=C::now();
  for(int j=0;j<n;j++)for(int a=0;a<(1<<n);a++)if(a>>j&1)f[a]+=f[a^(1<<j)];
  Solver v(p,D,f);double tm=elapsed(begin);
  begin=C::now();int N=v.opt(h,0,v.F[v.L]);Plan pn=v.finish(v.path);double tn=elapsed(begin);
  begin=C::now();int W=v.opt(h,1,v.F[v.L]);Plan pw=W==N?pn:v.finish(v.path);double tw=elapsed(begin);
  rusage usage;getrusage(RUSAGE_SELF,&usage);
  auto calls=v.calls,visits=v.visits;
  int g=0;for(int i=1;i<k;i++)g=max(g,D[i]-D[i-1]-1);
  int b=0,u=-1,hn=-1,hw=-1,q=-1,hn1=-1,hw1=-1,q1=-1;
  for(int a=0;a<=v.z;a++)if(v.c[a]<=h)b=max(b,f[v.z]-f[v.z^a]);
  int screen=(g==0?1:h<*min_element(p.begin(),p.end())?2:*max_element(p.begin(),p.end())==1?3:N==0?4:v.delta(h,N-1)==0?5:0);
  assert(!screen||W==N);
  if(kind==1||kind==2){
   hn=v.lead(0,0);hw=v.lead(0,1);q=v.delta(hw,0);
   hn1=v.lead(1,0);hw1=v.lead(1,1);q1=v.delta(hw1,1);
   assert(hw<=hn&&hn<=hw+q&&q<=g&&hw1<=hn1&&hn1<=hw1+q1&&q1<=g);
   if(n<=12){u=v.cap(h,N);assert(N-W<=u&&u<=b);}
  }
  assert(N>=W&&N-W<=b);
  for(auto pair:{make_pair(N,pn),make_pair(W,pw)}){
   int worst=0;for(int d:D)worst=max(worst,v.score(pair.second,h,d));assert(worst==pair.first);
  }
  cout<<key<<","<<n<<","<<h<<","<<k<<","<<g<<","<<N<<","<<W<<","<<b<<","<<u<<","<<tm<<","<<tn<<","<<tw<<","<<visits<<","<<calls<<","<<usage.ru_maxrss<<","<<screen<<","<<hn<<","<<hw<<","<<q<<","<<hn1<<","<<hw1<<","<<q1;
  for(auto&z:{pn,pw}){cout<<",";for(auto [s,j]:z)cout<<s<<":"<<j<<" ";}
  if(kind==2)for(int radius:{1,2,3,5}){
   set<int> pts;for(int d:D)for(int i=-radius;i<=radius;i++)if(d+i>0&&d+i<=v.T)pts.insert(d+i);
   int a=0,b=0,e=0,f=0;
   for(int d:pts){
    int x=v.score(pn,h,d),y=v.score(pw,h,d);
    a=max(a,x);b=max(b,y);e+=x;f+=y;
   }
   v.d.assign(pts.begin(),pts.end());v.L=v.d.back();
   int x=v.opt(h,0,a),y=v.opt(h,1,b);
   assert(x>=N&&y>=W&&x>=y&&x<=a&&y<=b);
   cout<<","<<a<<","<<b<<","<<x<<","<<y<<","<<double(e)/pts.size()<<","<<double(f)/pts.size();
  }
  cout<<"\n";
 }
 return 0;
}
