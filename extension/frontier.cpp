// Exact frontier oracle, fixed and adaptive baselines, bounded search with certificates.
#include <bits/stdc++.h>
using namespace std;
using V=vector<int>;
using Mask=array<unsigned long long,3>;
using Clock=chrono::steady_clock;
bool has(const Mask& s,int j){return (s[j/64]>>(j%64))&1;}
Mask add(Mask s,int j){s[j/64]|=1ULL<<(j%64);return s;}
bool alternate=false;
struct State{
 string seq;Mask s{};int t=0,r=0,total=0,val=0;
 bool operator<(const State& z)const{if(alternate)return tie(r,z.val,total,s)<tie(z.r,val,z.total,z.s);return tie(r,total,z.val,s)<tie(z.r,z.total,val,z.s);}
};
int n,m,T,H;V p,F,freq;vector<V> orders;
V oracle(){
 // At each cut, at most one order is live. Flag = all its processed jobs selected.
 vector<V> dp(2,V(T+1,-1000000));dp[1][0]=0;
 for(int j=0;j<n;j++){
  int singles=0,in=-1,out=-1;bool uses=false;
  for(int l=0;l<m;l++){
   auto& e=orders[l];
   if(e.front()==j&&e.back()==j)singles++;
   if(e.front()<j&&e.back()>=j){assert(in<0);in=l;uses=binary_search(e.begin(),e.end(),j);}
   if(e.front()<=j&&e.back()>j){assert(out<0);out=l;}
  }
  vector<V> nd(2,V(T+1,-1000000));
  for(int flag:{0,1})for(int pick:{0,1}){
   int ok=flag&&(!uses||pick);
   int next=out<0?1:out==in?ok:pick;
   int value=pick*singles+(in>=0&&orders[in].back()==j&&ok);
   for(int t=0;t+pick*p[j]<=T;t++)
    nd[next][t+pick*p[j]]=max(nd[next][t+pick*p[j]],dp[flag][t]+value);
  }
  dp.swap(nd);
 }
 for(int t=1;t<=T;t++)dp[1][t]=max(dp[1][t],dp[1][t-1]);
 assert(dp[1][T]==m);return dp[1];
}
struct Gain{int v[11]={};};
Gain residual(const Mask& s){
 // All times >=4, at most two additional jobs fit in H<=10.
 int one[192]={},base=0;vector<pair<int,int>> pairs;
 for(auto& e:orders){
  int a=-1,b=-1,count=0;
  for(int j:e)if(!has(s,j)){if(++count==1)a=j;else if(count==2)b=j;else break;}
  if(!count)base++;else if(count==1)one[a]++;else if(count==2&&p[a]+p[b]<=H)pairs.emplace_back(a,b);
 }
 Gain g;g.v[0]=base;
 if(!H)return g;
 int top[11]={},second[11]={};
 for(int j=0;j<n;j++)if(!has(s,j)&&p[j]<=H){
  int t=p[j],v=one[j];if(v>=top[t]){second[t]=top[t];top[t]=v;}else second[t]=max(second[t],v);
 }
 for(int k=4;k<=H;k++){
  g.v[k]=base+top[k];
  for(int u=4;u<=k/2;u++)g.v[k]=max(g.v[k],base+top[u]+(2*u==k?second[u]:top[k-u]));
 }
 sort(pairs.begin(),pairs.end());
 for(size_t l=0,r;l<pairs.size();l=r){
  for(r=l+1;r<pairs.size()&&pairs[r]==pairs[l];r++);
  auto [a,b]=pairs[l];int t=p[a]+p[b];g.v[t]=max(g.v[t],base+one[a]+one[b]+int(r-l));
 }
 for(int k=1;k<=H;k++)g.v[k]=max(g.v[k],g.v[k-1]);
 return g;
}
State step(const State& a,int j,const Gain& g){
 State s=a;s.seq.push_back(char(j));s.s=add(a.s,j);s.t+=p[j];s.val=g.v[0];
 for(int t=a.t+H+1;t<=min(T,s.t+H);t++){
  int loss=F[t]-(t<s.t?a.val:g.v[t-s.t]);assert(loss>=0);
  s.r=max(s.r,loss);s.total+=loss;
 }
 return s;
}
State greedy(int kind){
 State a;
 for(int k=0;k<n;k++){
  int choice=-1;double best=-1;
  for(int j=0;j<n;j++)if(!has(a.s,j)){
   double val=kind==0?freq[j]:kind==1?double(freq[j])/p[j]:double(residual(add(a.s,j)).v[0]-a.val)/p[j];
   if(val>best){best=val;choice=j;}
  }
  a=step(a,choice,residual(add(a.s,choice)));
 }
 return a;
}
pair<int,State> beam(int width,bool reverse=false){
 vector<State> layer(1);int lb=m;
 if(reverse){
  for(int j=0;j<n;j++)layer[0].s=add(layer[0].s,j);
  layer[0].t=T;layer[0].val=m;
 }
 for(int k=0;k<n;k++){
  map<Mask,pair<State,Gain>> nodes;
  for(auto& a:layer){
   Gain after{};if(reverse)after=residual(a.s);
   for(int j=0;j<n;j++)if(has(a.s,j)==reverse){
   Mask mask=a.s;mask[j/64]^=1ULL<<(j%64);
   auto [it,fresh]=nodes.try_emplace(mask);
   auto& [state,g]=it->second;
   if(fresh)g=residual(mask);
   State x;
   if(reverse){
    State prev=a;prev.s=mask;prev.t-=p[j];prev.val=g.v[0];
    State tmp=step(prev,j,after);x=prev;x.r=tmp.r;x.total=tmp.total;
    x.seq.insert(x.seq.begin(),char(j));
   }else x=step(a,j,g);
   if(fresh||x<state)state=x;
  }
  }layer.clear();for(auto& x:nodes)layer.push_back(x.second.first);
  sort(layer.begin(),layer.end());
  if(int(layer.size())>width){lb=min(lb,layer[width].r);layer.resize(width);}
 }
 return {min(lb,layer[0].r),layer[0]};
}

int evaluate(const string& seq){
 State a;assert(int(seq.size())==n);
 for(unsigned char j:seq){assert(!has(a.s,j));a=step(a,j,residual(add(a.s,j)));}
 assert(a.val==m);return a.r;
}
int main(){
 int id,mode;
 cout<<"id,mode,n,h,T,frequency,density,greedy,lower8,upper8,lower32,upper32,lower_rev,upper_rev,lower,upper,delay5,delay10,oracle_ms,search_ms,sequence\n";
 ofstream out("oracle_check.txt");
 while(cin>>id>>mode>>n>>m){
  assert(n<=192);p.resize(n);for(int& x:p){cin>>x;assert(x>=4);}
  T=accumulate(p.begin(),p.end(),0);orders.resize(m);freq.assign(n,0);
  for(auto& e:orders){int k;cin>>k;e.resize(k);for(int& x:e){cin>>x;freq[x]++;}assert(is_sorted(e.begin(),e.end()));}
  auto t=Clock::now();F=oracle();auto t1=Clock::now();
  out<<id<<" "<<mode;for(int x:F)out<<" "<<x;out<<"\n";
  for(int h:{0,10}){
   auto start=Clock::now();H=h;State f=greedy(0),d=greedy(1),g=greedy(2);
   auto [l,u]=beam(8);auto [L,U]=beam(32);auto [bl,bu]=beam(32,true);
   double ms=chrono::duration<double,milli>(Clock::now()-start).count();
   int lower=max({l,L,bl});State best=min({f,d,g,u,U,bu});assert(lower<=best.r);
   assert(evaluate(best.seq)==best.r);
   H=max(0,h-5);int late=evaluate(best.seq);H=0;int fixed=evaluate(best.seq);
   assert(late>=best.r&&fixed>=late);
   cout<<id<<","<<mode<<","<<n<<","<<h<<","<<T<<","<<f.r<<","<<d.r<<","<<g.r<<","<<l<<","<<u.r<<","<<L<<","<<U.r<<","<<bl<<","<<bu.r<<","<<lower<<","<<best.r<<","<<late<<","<<fixed<<","<<chrono::duration<double,milli>(t1-t).count()<<","<<ms<<",";
   for(unsigned char j:best.seq)cout<<int(j)<<" ";
   cout<<"\n";
  }
 }
 return 0;
}
