// Deadline calendars. Run via study.py. Integer scores; missing deadlines are not evaluated.
#define main archived_main
#include "../extension/frontier.cpp"
#undef main
using Plan=vector<pair<int,int>>;
using LL=long long;
int R,limit,L,slack,versionCode;
bool waitOK,smallCase;
V D,prevSame,costs,values,price;
LL expanded,checks,skipped,pruned,hits;
Plan road,best;
map<Mask,int> dead;
V fullTables(){
 int size=1<<n;
 values.assign(size,0);costs.assign(size,0);
 for(auto&e:orders){int x=0;for(int j:e)x|=1<<j;values[x]++;}
 for(int j=0;j<n;++j)for(int x=0;x<size;x++)if(x>>j&1)values[x]+=values[x^(1<<j)];
 V out(T+1);
 for(int x=1;x<size;++x){
  costs[x]=costs[x&(x-1)]+p[__builtin_ctz(x)];
  out[costs[x]]=max(out[costs[x]],values[x]);
 }
 for(int t=1;t<=T;t++)out[t]=max(out[t],out[t-1]);
 return out;
}
Gain gain(Mask a){
 if(!smallCase)return residual(a);
 Gain g;int x=int(a[0]),z=((1<<n)-1)^x;
 for(int y=z;;y=(y-1)&z){
  if(costs[y]<=H)g.v[costs[y]]=max(g.v[costs[y]],values[x|y]);
  if(!y)break;
 }
 for(int t=1;t<=H;++t)g.v[t]=max(g.v[t],g.v[t-1]);
 return g;
}
// Re-evaluate the entire path by message windows. A missing tail means wait.
int score(const Plan& plan){
 Mask a{};int arrival=0,loss=0;Gain before=gain(a);
 auto d=upper_bound(D.begin(),D.end(),H);
 for(auto [s,j]:plan){
  assert(s>=arrival&&!has(a,j));a=add(a,j);Gain after=gain(a);arrival=s+p[j];
  while(d!=D.end()&&*d<=arrival+H){
   int t=*d++;
   int v=t<=s+H?before.v[H]:t<arrival?before.v[0]:after.v[t-arrival];
   assert(v<=F[t]);loss=max(loss,F[t]-v);
  }
  before=after;
 }
 while(d!=D.end()){loss=max(loss,F[*d]-before.v[H]);++d;}
 return loss;
}
// Allocate a downward-rounded share of each missing job's time to each order.
bool chargeFail(Mask a,int t){
 V c;
 for(auto&e:orders){int w=0;for(int j:e)if(!has(a,j))w+=price[j];c.push_back(w);}
 sort(c.begin(),c.end());
 int idx=0;LL total=0;
 for(auto it=upper_bound(D.begin(),D.end(),t+H);it!=D.end();++it){
  while(idx<F[*it]-R)total+=c[idx++];
  if(total>1024LL*(*it-t))return true;
 }
 return false;
}
struct Arc{int next,value;};
Arc arc[192][2][2];
void prepare(){
 for(int j=0;j<n;++j){
  int singles=0,in=-1,out=-1;bool uses=false;
  for(int l=0;l<m;l++){
   auto&e=orders[l];
   if(e.front()==j&&e.back()==j)singles++;
   if(e.front()<j&&e.back()>=j){assert(in<0);in=l;uses=binary_search(e.begin(),e.end(),j);}
   if(e.front()<=j&&e.back()>j){assert(out<0);out=l;}
  }
  for(int flag:{0,1})for(int pick:{0,1}){
   int ok=flag&&(!uses||pick);
   arc[j][flag][pick]={out<0?1:out==in?ok:pick,pick*singles+(in>=0&&orders[in].back()==j&&ok)};
  }
 }
}
// Relax future decisions separately at each possible deadline after arrival.
bool conditionalFail(Mask a,int t){
 int cap=L-t,upto=0;
 vector<V> dp(2,V(cap+1,-1000000)),nd=dp;dp[1][0]=0;
 for(int j=0;j<n;j++){
  bool fixed=has(a,j);int k=fixed?0:p[j];
  for(auto&v:nd)fill_n(v.begin(),min(upto+k,cap)+1,-1000000);
  for(int flag:{0,1})for(int pick=fixed;pick<=1;pick++){
   auto [q,v]=arc[j][flag][pick];int shift=pick*k;
   int end=min(upto,cap-shift);
   for(int x=0;x<=end;x++)nd[q][x+shift]=max(nd[q][x+shift],dp[flag][x]+v);
  }
  dp.swap(nd);upto=min(cap,upto+k);
 }
 int v=0,x=0;
 for(auto d=upper_bound(D.begin(),D.end(),t+H);d!=D.end();++d){
  while(x<=*d-t){v=max(v,dp[1][x]);++x;}
  if(v<F[*d]-R)return true;
 }
 return false;
}
struct Choice{int j;double key;};
int dfs(Mask a,int t,int idle,Gain before){
 if(t+H>=L||F[L]-before.v[0]<=R|| (waitOK&&F[L]-before.v[H]<=R))return 1;
 auto z=dead.find(a);
 if(z!=dead.end()&&z->second<=t){hits++;return 0;}
 if(++expanded>limit)return -1;
 if(versionCode!=2&&(chargeFail(a,t)||(versionCode==3&&conditionalFail(a,t)))){pruned++;dead[a]=t;return 0;}
 vector<Choice> options;int count[192]={};
 for(auto&e:orders){int x=-1;for(int i:e)if(!has(a,i)){if(x!=-1){x=-2;break;}x=i;}if(x>=0)count[x]++;}
 for(int j=0;j<n;j++)if(!has(a,j)&&(prevSame[j]<0||has(a,prevSame[j])))
  options.push_back({j,(count[j]+.05*(freq[j]-count[j])+.01)/p[j]});
 sort(options.begin(),options.end(),[](auto x,auto y){return x.key==y.key?x.j<y.j:x.key>y.key;});
 auto first=upper_bound(D.begin(),D.end(),t+H);
 for(auto c:options){
  int j=c.j,s=t;
  Mask b=add(a,j);Gain after{};bool ready=false;
  while(true){
   checks++;
   int u=s+p[j],bad=-1;
   auto d=upper_bound(first,D.end(),s+H);
   if(d!=first&&F[*(d-1)]-before.v[H]>R)break;
   for(;d!=D.end()&&*d<=u+H;++d){
    if(*d>=u&&!ready){after=gain(b);ready=true;}
    if(F[*d]-(*d<u?before.v[0]:after.v[*d-u])>R){bad=*d;break;}
   }
   if(bad<0){
    if(!ready)after=gain(b);
    road.emplace_back(s,j);
    int ok=dfs(b,u,idle+s-t,after);
    if(ok)return ok;
    road.pop_back();break;
   }
   if(!waitOK)break;
   int next=versionCode==1?s+1:bad-H;
   skipped+=next-s-1;s=next;
   if(idle+s-t>slack)break;
  }
 }
 dead[a]=t;return 0;
}
int main(){
 string key;int kind,q,w,seedlen;
 while(cin>>key>>kind>>H>>w>>versionCode>>limit>>q){
  smallCase=(kind==1);waitOK=w;D.resize(q);for(int&x:D)cin>>x;
  cin>>seedlen;V seed(seedlen);for(int&j:seed)cin>>j;
  int id,mode;cin>>id>>mode>>n>>m;
  assert(n<=192&&H>=0&&H<=10&&(!kind||n<=20));p.resize(n);for(int&x:p){cin>>x;assert(x>0&&(kind||x>=4));}
  T=accumulate(p.begin(),p.end(),0);
  if(!q){D.resize(T);iota(D.begin(),D.end(),1);}
  L=D.back();assert(L<=T&&is_sorted(D.begin(),D.end()));
  orders.resize(m);freq.assign(n,0);vector<V> sig(n);
  for(int j=0;j<n;j++)sig[j]={p[j]};
  for(int i=0;i<m;i++){
   auto&e=orders[i];int k;cin>>k;e.resize(k);
   for(int&j:e){cin>>j;freq[j]++;if(k>1)sig[j].push_back(i);}
   assert(is_sorted(e.begin(),e.end()));
  }
  map<V,int> last;prevSame.assign(n,-1);price.resize(n);
  for(int j=0;j<n;j++){
   price[j]=(1024*p[j])/max(1,freq[j]);
   sig[j].push_back(-1-freq[j]);if(last.count(sig[j]))prevSame[j]=last[sig[j]];last[sig[j]]=j;
  }
  auto start=Clock::now();
  F=kind?fullTables():oracle();if(versionCode==3){assert(!kind);prepare();}
  if(!seedlen){seed.resize(n);iota(seed.begin(),seed.end(),0);
   stable_sort(seed.begin(),seed.end(),[](int j,int k){return freq[j]*p[k]>freq[k]*p[j];});}
  best.clear();int u=0;
  for(int j:seed){best.emplace_back(u,j);u+=p[j];}
  int initial=score(best),ub=initial,lb=0;
  hits=checks=skipped=pruned=expanded=0;
  while(ub>lb){
   R=versionCode==4?lb:ub-1;dead.clear();road.clear();
   slack=L-int(lower_bound(F.begin(),F.end(),F[L]-R)-F.begin());
   int ok=0,startMax=versionCode==5?min(slack,max(0,L-H)):0;
   for(int shift=0;shift<=startMax;shift++){
    auto lastKnown=upper_bound(D.begin(),D.end(),shift+H);
    if(lastKnown!=D.begin()&&F[*(lastKnown-1)]-F[min(H,T)]>R)break;
    dead.clear();road.clear();ok=dfs({},shift,shift,gain({}));
    if(ok)break;
   }
   if(ok<0)break;
   if(!ok){lb=R+1;continue;}
   if(!waitOK){
    Mask done{};int tm=(versionCode==5&&road.empty()?max(0,L-H):0);
    for(auto [s,j]:road){done=add(done,j);tm=s+p[j];}
    for(int j=0;j<n;j++)if(!has(done,j)){road.emplace_back(tm,j);tm+=p[j];}
   }
   best=road;ub=score(best);assert(ub<=R);
  }
  auto us=chrono::duration_cast<chrono::microseconds>(Clock::now()-start).count();
  cout<<key<<","<<initial<<","<<lb<<","<<ub<<","<<expanded<<","<<checks<<","<<skipped<<","<<pruned<<","<<hits<<","<<us<<",";
  for(auto [s,j]:best)cout<<s<<":"<<j<<" ";
  cout<<endl;
 }
 return 0;
}
