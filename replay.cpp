// Verify the exact-service policy by enumerating every possible post-signal final set.
// One pass per batch: sets are eligible until the first absent job on the path starts.
#include <bits/stdc++.h>
using namespace std;
int main(int argc,char** argv){
 if(argc!=3)return 2;
 ifstream data(argv[1]),results(argv[2]);
 map<int,vector<int>> orders;
 int id,m;
 while(data>>id>>m){auto& a=orders[id];a.resize(m);for(auto& x:a)data>>x;}
 string line;getline(results,line);int checked=0;
 const int N=1<<20;
 vector<int> f(N),cost(N),pos(20),p(20),rankmask(N);
 while(getline(results,line)){
  replace(line.begin(),line.end(),',',' ');
  istringstream row(line);int mode,T,loss,b,h,h1,h2,h5,b1,b2;string path,duration;
  if(!(row>>id>>m>>mode>>T>>loss>>b>>h>>path>>h1>>h2>>h5>>b1>>b2>>duration))return 3;
  assert(orders.at(id).size()==size_t(m)&&path.size()==20&&duration.size()==20);
  int start[21]={},seen=0;
  for(int j=0;j<20;j++){
   int i=path[j]-'A';assert(i>=0&&i<20);pos[i]=j;seen|=1<<i;
   p[i]=duration[i]-'0';start[j+1]=start[j]+p[i];
  }
  assert(seen==N-1&&start[20]==T);
  fill(f.begin(),f.end(),0);
  for(int x:orders.at(id))f[x]++;
  for(int bit=1;bit<N;bit*=2)for(int j=0;j<N;j+=2*bit)
   for(int i=j;i<j+bit;i++)f[i+bit]+=f[i];
  vector<int> oracle(T+1),reachable(T+1);
  // A set must contain all jobs begun strictly before revelation if they finish
  // by t. Handle deadlines during a committed job separately below.
  for(int s=0;s<N;s++){
   if(s){
    int i=__builtin_ctz(s),a=s&(s-1);
    cost[s]=cost[a]+p[i];rankmask[s]=rankmask[a]|(1<<pos[i]);
   }
   int t=cost[s],k=__builtin_ctz(~unsigned(rankmask[s]));
   oracle[t]=max(oracle[t],f[s]);
   for(int u=t;u<=min(T,start[k]+h);u++)reachable[u]=max(reachable[u],f[s]);
  }
  int mask=0;
  for(int k=0;k<20;k++){
   for(int t=start[k];t<start[k+1];t++)reachable[t]=max(reachable[t],f[mask]);
   mask|=1<<(path[k]-'A');
  }
  for(int t=1;t<=T;t++){
   oracle[t]=max(oracle[t],oracle[t-1]);
   if(oracle[t]!=reachable[t]){cerr<<id<<" "<<mode<<" "<<t<<endl;return 4;}
   checked++;
  }
 }
 if(!checked)return 5;
 cout<<argv[2]<<" "<<checked<<" positive deadlines verified\n";
}
