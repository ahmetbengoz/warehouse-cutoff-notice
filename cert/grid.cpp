// Independent full time-indexed minimax DP. No calls to the search or frontier code.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
int main(){
 int n,m,h,q,sn,si,sw,cases=0;
 while(cin>>n>>m>>h>>q>>sn>>si>>sw){
  vector<int>d(q),p(n),edge(m);
  for(int&x:d)cin>>x;
  for(int&x:p)cin>>x;
  for(int&x:edge){int k,j;cin>>k;while(k--){cin>>j;x|=1<<j;}}
  int z=1<<n,T=accumulate(p.begin(),p.end(),0);
  vector<int>F(T+1),f(z),c(z);
  for(int a=0;a<z;a++){
   for(int i=0;i<n;i++)if(a>>i&1)c[a]+=p[i];
   for(int e:edge)if((a&e)==e)f[a]++;
   F[c[a]]=max(F[c[a]],f[a]);
  }
  for(int t=1;t<=T;t++)F[t]=max(F[t],F[t-1]);
  vector<vector<int>>V(z,vector<int>(h+1));
  for(int a=0;a<z;a++){
   int u=(z-1)^a;
   for(int b=u;;b=(b-1)&u){
    if(c[b]<=h)V[a][c[b]]=max(V[a][c[b]],f[a|b]);
    if(!b)break;
   }
   for(int t=1;t<=h;t++)V[a][t]=max(V[a][t],V[a][t-1]);
  }
  int L=max(0,d.back()-h);
  vector<vector<int>>N(L+1,vector<int>(z)),W=N;
  int initial=0;
  for(int t=L-1;t>=0;t--){
   auto it=upper_bound(d.begin(),d.end(),t+h);
   for(int a=0;a<z-1;a++)if(c[a]<=t){
    int pause=(*it==t+1+h?F[*it]-V[a][h]:0);
    int wait=max(pause,W[t+1][a]),go=m;
    for(int j=0;j<n;j++)if(!(a>>j&1)){
     int b=a|(1<<j),u=t+p[j],local=0;
     for(auto x=it;x!=d.end()&&*x<=u+h;++x)
      local=max(local,F[*x]-(*x<u?f[a]:V[b][*x-u]));
     go=min(go,max(local,N[min(u,L)][b]));
     wait=min(wait,max(local,W[min(u,L)][b]));
    }
    N[t][a]=go;W[t][a]=wait;
    if(!a)initial=min(go,max(pause,initial));
   }
  }
  assert(N[0][0]==sn&&initial==si&&W[0][0]==sw);cases++;
 }
 cout<<"PASS "<<cases<<" calendar triples by direct time-indexed Bellman DP"<<endl;
}
