// Time-expanded recursion. No dependency on subset search, cap search or their caches.
// In W, hold the wide objective fixed and minimize nominal loss directly.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
#include <numeric>
using namespace std;
int main(){
 int n,m,k,h,kind;string id;
 while(cin>>id>>kind>>n>>m>>k>>h){
  vector<int> p(n),D(k);
  for(auto &x:p)cin>>x;
  for(auto &d:D)cin>>d;
  const int Z=(1<<n)-1,T=accumulate(p.begin(),p.end(),0),INF=1000000000;
  vector<pair<int,int>> rewards(m);
  for(auto &v:rewards)cin>>v.first>>v.second;
  vector<int> f(Z+1),c(Z+1),F(T+1);
  for(int a=0;a<=Z;a++){
   for(auto [b,v]:rewards)if((a&b)==b)f[a]+=v;
   for(int j=0;j<n;j++)if(a>>j&1)c[a]+=p[j];
   F[c[a]]=max(F[c[a]],f[a]);
  }
  for(int i=1;i<=T;i++)F[i]=max(F[i],F[i-1]);
  // Best payoff after a message at a free epoch, by processing zero or more jobs.
  vector<vector<int>> val(h+1,f);
  for(int t=1;t<=h;t++)for(int a=0;a<=Z;a++)for(int j=0;j<n;j++)
   if(!(a>>j&1)&&p[j]<=t)val[t][a]=max(val[t][a],val[t-p[j]][a|(1<<j)]);
  for(int radius:{1,2}){
   vector<int> type(T+1);
   int last=0;
   for(int d:D)for(int e=max(1,d-radius);e<=min(T,d+radius);e++){
    type[e]=max(type[e],1+int(e==d));last=max(last,max(0,e-h));
   }
   int wide=INF;
   cout<<id<<","<<radius;
   for(int waiting:{0,1}){
    vector<vector<int>> cost(last+1,vector<int>(Z+1,-1));
    auto solve=[&](auto &self,int t,int a)->int{
     if(t>last)return 0;
     int &z=cost[t][a];if(z>=0)return z;
     // Signal(s) at 0 always earn F(d). For t>0 the only possible date is t+h.
     int loss=t>0&&type[t+h]?F[t+h]-val[h][a]:0;
     if(loss>wide)return z=INF;
     int current=waiting&&t>0&&type[t+h]!=2?0:loss;
     if(t==last||a==Z)return z=current;
     int best=INF;
     if(waiting)best=self(self,t+1,a);
     for(int j=0;j<n&&best>current;j++)if(!(a>>j&1)){
      int b=a|(1<<j),end=t+p[j],peak=0;
      // Evaluate all strictly interior signal epochs. Endpoints are free states.
      for(int s=t+1;s<end&&s<=last;s++){
       int d=s+h;if(!type[d])continue;
       int loss=F[d]-(d<end?f[a]:val[d-end][b]);
       if(loss>wide){peak=INF;break;}
       if(!waiting||type[d]==2)peak=max(peak,loss);
      }
      if(peak<best)best=min(best,max(peak,self(self,end,b)));
     }
     return z=max(current,best);
    };
    int result=solve(solve,0,0);
    if(!waiting)wide=result;
    assert(result<=wide);
    cout<<","<<result;
   }
   cout<<'\n';
  }
 }
}
