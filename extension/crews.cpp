// Two identical crews. Exact informed curve and exact continuations for given lists.
#define main serial_main
#include "frontier.cpp"
#undef main
struct Cut {int singles=0,in=-1,out=-1;bool uses=false,ends=false;};
vector<Cut> cuts;
void prepare(){
 cuts.assign(n,{});
 for(int j=0;j<n;j++){
  Cut& c=cuts[j];
  for(int l=0;l<m;l++){
   auto& e=orders[l];
   if(e.front()==j&&e.back()==j)c.singles++;
   if(e.front()<j&&e.back()>=j){
    assert(c.in<0);c.in=l;c.uses=binary_search(e.begin(),e.end(),j);c.ends=e.back()==j;
   }
   if(e.front()<=j&&e.back()>j){assert(c.out<0);c.out=l;}
  }
 }
}
// status -1 free, 0 committed late, 1 committed on time
V pack(int A,int B,const V& status){
 int stride=B+1,N=(A+1)*stride;
 V cur(2*N,-1000000),next(2*N);cur[N]=0;
 for(int j=0;j<n;j++){
  auto c=cuts[j];fill(next.begin(),next.end(),-1000000);
  for(int flag:{0,1})for(int pick:{0,1}){
   if(status[j]>=0&&pick!=status[j])continue;
   int ok=flag&&(!c.uses||pick);
   int f=c.out<0?1:c.in==c.out?ok:pick;
   int gain=pick*c.singles+(c.ends&&ok);
   int cost=status[j]<0&&pick?p[j]:0;
   for(int side=0;side<=(cost>0);side++){
    int u=side?0:cost,v=side?cost:0;
    for(int a=0;a+u<=A;a++){
     int i=flag*N+a*stride,k=f*N+(a+u)*stride+v;
     for(int b=0;b+v<=B;b++)next[k+b]=max(next[k+b],cur[i+b]+gain);
    }
   }
  }
  cur.swap(next);
 }
 V ans(max(A,B)+1,-1);
 for(int i=0;i<=A;i++)for(int j=0;j<=B;j++)
  ans[max(i,j)]=max(ans[max(i,j)],cur[N+i*stride+j]);
 partial_sum(ans.begin(),ans.end(),ans.begin(),[](int a,int b){return max(a,b);});
 return ans;
}
struct Schedule{
 V start,end,count;
 Schedule(const string& seq):start(n),end(n),count(T+1){
  int avail[2]={};V seen(n);
  for(unsigned char j:seq){
   assert(!seen[j]++);int r=avail[1]<avail[0];start[j]=avail[r];end[j]=(avail[r]+=p[j]);
  }
  for(auto& e:orders){int t=0;for(int j:e)t=max(t,end[j]);count[t]++;}
  partial_sum(count.begin(),count.end(),count.begin());
 }
};
int main(){
 int id,mode;
 while(cin>>id>>mode>>n>>m){
  p.resize(n);for(int& x:p)cin>>x;
  orders.resize(m);freq.assign(n,0);
  for(auto& e:orders){int k;cin>>k;e.resize(k);for(int& x:e){cin>>x;freq[x]++;}}
  if(!mode||n<3||(n>8&&n<25))continue;
  T=accumulate(p.begin(),p.end(),0);prepare();
  string seq;for(int i=0;i<n;i++)seq.push_back(char(i));
  Schedule initial(seq);int C=*max_element(initial.end.begin(),initial.end.end());
  V opt=pack(C,C,V(n,-1));assert(opt.back()==m);
  F=oracle();H=0;
  vector<string> lists;for(int r:{0,1,2})lists.push_back(greedy(r).seq);
  vector<V> check(3,V(C+1,-1));
  if(n<=8){
   V brute(C+1);
   do{
    Schedule z(seq);
    for(int t=0;t<=C;t++)brute[t]=max(brute[t],z.count[t]);
    for(int r=0;r<3;r++){
     int first=0;while(first<n&&seq[first]==lists[r][first])first++;
     int last=first==n?C:min(C,z.start[(unsigned char)seq[first]]+10);
     for(int t=0;t<=last;t++)check[r][t]=max(check[r][t],z.count[t]);
    }
   }while(next_permutation(seq.begin(),seq.end()));
   assert(opt==brute);
  }
  for(int r=0;r<3;r++){
   Schedule z(lists[r]);int fixed=0,notice=0;
   for(int t=0;t<=C;t++){
    int release=max(0,t-10);V status(n,-1);V busy;
    for(int j=0;j<n;j++)if(z.start[j]<release){
     status[j]=z.end[j]<=t;if(z.end[j]>release)busy.push_back(z.end[j]);
    }
    assert(busy.size()<=2);busy.resize(2,release);
    int val=pack(max(0,t-busy[0]),max(0,t-busy[1]),status).back();
    assert(z.count[t]<=val&&val<=opt[t]);
    if(n<=8)assert(check[r][t]==val);
    fixed=max(fixed,opt[t]-z.count[t]);notice=max(notice,opt[t]-val);
   }
   cout<<id<<","<<n<<","<<r<<","<<C<<","<<fixed<<","<<notice<<"\n";
  }
  if(n>=25)for(int h:{0,10})for(int w:{8,32})for(int alt:{0,1}){
   H=h;alternate=alt;
   auto f=beam(w),b=beam(w,true);
   assert(evaluate(f.second.seq)==f.second.r&&evaluate(b.second.seq)==b.second.r);
   cerr<<id<<","<<h<<","<<w<<","<<alt<<","<<f.second.r<<","<<b.second.r<<"\n";
  }
 }
}
