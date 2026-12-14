#include <bits/stdc++.h>
using namespace std;
using U=uint64_t;
U below(int b){return (U(1)<<b)-1;}
int last(U x){return x?63-__builtin_clzll(x):-1;}
int bit(int x){return __builtin_ctz(x);}
string run(int id,int n,const vector<int>& orders,int mode){
 int N=1<<n,M=N-1;
 vector<int> f(N),c(N),freq(n),p(n,1),ix(n);
 for(int b:orders){f.at(b)++;for(int x=b;x;x&=x-1)freq[bit(x)]++;}
 iota(ix.begin(),ix.end(),0);
 stable_sort(ix.begin(),ix.end(),[&](int i,int j){return freq[i]<freq[j];});
 for(int j=0;j<n;j++){
  if(mode==5)p[ix[n-1-j]]=1+3*j/n;
  if(mode==6)p[ix[(7*j+3)%n]]=1+3*j/n; // n=20 in matched experiments
  if(mode==1)p[ix[j]]=1+3*j/n;
  if(mode==2)p[ix[j]]=3-3*j/n;
  if(mode==3)p[j]=1+(j%3);
  if(mode==4)p[j]=1+int(2.0*freq[j]/max(1,freq[ix.back()])+0.5);
 }
 for(int b=1;b<N;b*=2)for(int j=0;j<N;j+=2*b)for(int i=j;i<j+b;i++)f[i+b]+=f[i];
 int T=accumulate(p.begin(),p.end(),0);assert(T<=62);
 vector<int> opt(T+1),buffer(N),r(N),next(N);
 vector<U> cover(N);
 for(int s=1;s<N;s++){
  c[s]=c[s&(s-1)]+p[bit(s)];
  opt[c[s]]=max(opt[c[s]],f[s]);
 }
 partial_sum(opt.begin(),opt.end(),opt.begin(),[](int a,int b){return max(a,b);});
 // Loss incurred while each next job runs; endpoint belongs to the next interval
 for(int s=1;s<N;s++){
  int best=INT_MAX,bmin=T;
  for(int x=s;x;x&=x-1){
   int a=s^(x&-x);
   int exceed=upper_bound(opt.begin(),opt.end(),f[a])-opt.begin();
   bmin=min(bmin,max(buffer[a],c[s]-exceed));
   best=min(best,max(r[a],opt[c[s]-1]-f[a]));
  }
  r[s]=best;buffer[s]=bmin;
 }
 ostringstream o;o<<id<<","<<orders.size()<<","<<mode<<","<<T<<","<<r[M]<<","<<buffer[M];
 for(int scenario:{0,1,2,5,-1,-2}){
  int tol=max(scenario,0),b=max(0,-scenario);
  for(int a=M;a>=0;a--){
   int end=upper_bound(opt.begin(),opt.end(),f[a]+tol)-opt.begin();
   end=min(T+1,end+b);
   U mask=below(end)&~below(c[a]);
   int best=T,j=-1;
   for(int x=M^a;x;x&=x-1){
    int s=a|(x&-x);
    mask|=cover[s];
    int bad=last((below(T+1)&~below(c[s]))&~cover[s]);
    if(end<c[s])bad=max(bad,c[s]-1);
    int h=max(r[s],bad-c[a]);
    if(h<best){best=h;j=bit(x);}
   }
   cover[a]=mask;r[a]=a==M?0:best;next[a]=j;
  }
  o<<","<<r[0];
  if(scenario==0){
   o<<",";
   for(int a=0;a!=M;a|=1<<next[a])o<<char('A'+next[a]);
  }
 }
 o<<",";for(int v:p)o<<v;
 return o.str();
}
int main(int argc,char**argv){
 int n=argc>1?stoi(argv[1]):20,id,m;assert(n>0&&n<=20);
 vector<pair<int,vector<int>>> cases;
 while(cin>>id>>m){vector<int>b(m);for(int&x:b)cin>>x;cases.emplace_back(id,move(b));}
 int modes=argc>2?stoi(argv[2]):5;
 int start=argc>3?stoi(argv[3]):0;
 vector<string> rows(cases.size()*modes);
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<(int)rows.size();i++)rows[i]=run(cases[i/modes].first,n,cases[i/modes].second,start+i%modes);
 cout<<"id,orders,mode,T,minimax,buffer,h0,path,h1,h2,h5,hB1,hB2,durations\n";
 for(auto&s:rows)cout<<s<<"\n";
}
