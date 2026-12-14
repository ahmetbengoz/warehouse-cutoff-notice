// GNU C++17. Fixed-sequence minimax and exact recourse for a specified lead time.
#include <bits/stdc++.h>
using namespace std;
using Clock=chrono::steady_clock;
using V=vector<int>;
int bit(int x){return __builtin_ctz(x);}
struct Case{int id,mode,n,m;V p,b;};
string solve(const Case& w,int H){
 auto start=Clock::now();
 int n=w.n,N=1<<n,T=accumulate(w.p.begin(),w.p.end(),0);
 V f(N),c(N),opt(T+1),r(N);
 for(int b:w.b)f[b]++;
 for(int l=1;l<N;l*=2)for(int j=0;j<N;j+=2*l)
  for(int s=j;s<j+l;s++)f[s+l]+=f[s];
 for(int s=1;s<N;s++){
  c[s]=c[s&(s-1)]+w.p[bit(s)];
  opt[c[s]]=max(opt[c[s]],f[s]);
 }
 for(int t=1;t<=T;t++)opt[t]=max(opt[t],opt[t-1]);
 for(int s=1;s<N;s++){
  int best=w.m;
  for(int x=s;x;x&=x-1){
   int a=s^(x&-x);best=min(best,max(r[a],opt[c[s]-1]-f[a]));
  }
  r[s]=best;
 }
 auto mid=Clock::now();
 int fixed=r.back(),adaptive=-1;
 if(H>=0){
  // Optimize earned orders within residual time k after compulsory set S.
  int K=H+1;V gain(size_t(N)*K);
  for(int s=N-1;s>=0;s--){
   int *g=&gain[size_t(s)*K];fill(g,g+K,f[s]);
   for(int x=(N-1)^s;x;x&=x-1){
    int j=bit(x);int *z=&gain[size_t(s|(1<<j))*K];
    for(int k=w.p[j];k<=H;k++)g[k]=max(g[k],z[k-w.p[j]]);
   }
   // Convert gains to suffix maxima of regret for deadlines at or after C(S).
   // Keep gains intact until all ancestors have been processed.
  }
  V suffix(K);
  for(int s=1;s<N;s++){
   int best=w.m;
   for(int k=H;k>=0;k--){
    int val=opt[min(T,c[s]+k)]-gain[size_t(s)*K+k];
    suffix[k]=max(val,k==H?0:suffix[k+1]);
   }
   for(int x=s;x;x&=x-1){
    int a=s^(x&-x),first=H+1-w.p[bit(x)];
    int cost=suffix[max(0,first)];
    if(first<0)cost=max(cost,opt[c[s]-1]-f[a]);
    best=min(best,max(r[a],cost));
   }
   r[s]=best;
  }
  adaptive=r.back();assert(adaptive<=fixed);
 }
 auto end=Clock::now();
 ostringstream out;out<<w.id<<","<<w.mode<<","<<n<<","<<fixed<<","<<adaptive<<","<<chrono::duration<double>(mid-start).count()<<","<<chrono::duration<double>(end-mid).count()<<",";
 for(int v:opt)out<<v<<" ";
 return out.str();
}
int main(int argc,char**argv){
 vector<Case> a;int id,mode,n,m;int h=argc>1?stoi(argv[1]):10;
 while(cin>>id>>mode>>n>>m){
  Case w{id,mode,n,m,V(n),V(m)};
  for(auto& p:w.p)cin>>p;
  for(int& b:w.b){
   int u;cin>>u;while(u--){int j;cin>>j;if(n<=24)b|=1<<j;}
  }
  if(n<=24)a.push_back(move(w));
 }
 vector<string> rows(a.size());
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<int(a.size());i++) rows[i]=solve(a[i],a[i].n<=20?h:-1);
 cout<<"id,mode,n,fixed,adaptive,fixed_s,recourse_s,oracle\n";
 for(auto& s:rows)cout<<s<<"\n";
}
