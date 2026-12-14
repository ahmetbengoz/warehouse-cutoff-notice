#include <bits/stdc++.h>
using namespace std;
int pc(int s){return __builtin_popcount(s);}
int high(int x){return x?31-__builtin_clz(x):-1;}
string solve(int id,int n,const vector<int>& orders){
 int N=1<<n,M=N-1;
 vector<int> f(N),opt(n+1),d(N),a(N),cnt(n);
 for(int b:orders) {f.at(b)++;for(int i=0;i<n;i++)cnt[i]+=b>>i&1;}
 for(int b=1;b<N;b*=2)for(int j=0;j<N;j+=2*b)for(int i=j;i<j+b;i++)f[i+b]+=f[i];
 for(int s=0;s<N;s++)opt[pc(s)]=max(opt[pc(s)],f[s]);
 ostringstream out;out<<id<<","<<orders.size();
 // Minimax additive loss and minimum total loss
 vector<int> maxAtMinSum(N),extra(N);
 for(int s=1;s<N;s++){
  int k=pc(s),loss=opt[k]-f[s],u=INT_MAX,v=INT_MAX,w=INT_MAX,e=INT_MAX;
  for(int x=s;x;x&=x-1){
   int p=s^(x&-x);
   u=min(u,d[p]);e=min(e,extra[p]);
   if(a[p]<v || (a[p]==v && maxAtMinSum[p]<w)){v=a[p];w=maxAtMinSum[p];}
  }
  d[s]=max(u,loss);a[s]=v+loss;maxAtMinSum[s]=max(loss,w);
  extra[s]=max(e,opt[k-1]-f[s]);
 }
 out<<","<<d[M]<<","<<a[M]<<","<<maxAtMinSum[M]<<","<<extra[M];
 for(int mode=0;mode<2;mode++){
  int s=0,r=0,total=0;
  for(int k=1;k<=n;k++){
   tuple<int,int,int> best{-1,-1,-1};int t=0;
   for(int i=0;i<n;i++)if(!(s>>i&1)){
    int z=s|(1<<i);
    auto score=make_tuple(mode==0?cnt[i]:f[z],mode==1?cnt[i]:0,-i);
    if(score>best){best=score;t=z;}
   }
   s=t;r=max(r,opt[k]-f[s]);total+=opt[k]-f[s];
  }
  out<<","<<r<<","<<total;
 }
 for(int tol:{0,1,2,5}){
  // Superset union of attainable horizon bits and reverse bottleneck DP
  for(int s=M;s>=0;s--){
   int k=pc(s),mask=(opt[k]-f[s]<=tol)<<k,tail=n;
   for(int x=M^s;x;x&=x-1){
    int z=s|(x&-x);mask|=a[z];tail=min(tail,d[z]);
   }
   a[s]=mask;int bad=high(((N*2-1)^mask)>>k)+1;
   d[s]=max(bad,s==M?0:tail);
  }
  out<<","<<d[0];
 }
 return out.str();
}
int main(int argc,char**argv){
 int n=argc>1?stoi(argv[1]):20,id,m;assert(n>0&&n<=25);
 vector<pair<int,vector<int>>> cases;
 while(cin>>id>>m){vector<int>b(m);for(int&x:b)cin>>x;cases.emplace_back(id,move(b));}
 vector<string> rows(cases.size());
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<(int)cases.size();i++)rows[i]=solve(cases[i].first,n,cases[i].second);
 cout<<"id,orders,minimax,sum_min,sum_policy_max,extra,frequency,frequency_sum,greedy,greedy_sum,h0,h1,h2,h5\n";
 for(auto&s:rows)cout<<s<<"\n";
}
