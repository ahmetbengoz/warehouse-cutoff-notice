// Enumerate non-idling priority lists. Lists with the same committed prefix
// are contiguous in lexicographic order, including when two crews start together.
#include <bits/stdc++.h>
using namespace std;
struct Schedule{array<int,8> seq,start,end; vector<int> value;};
int main(){
 int id,v,n,m;
 cout<<"id,n,crews,fixed,notice,full\n";
 while(cin>>id>>v>>n>>m){
  vector<int> p(n);for(int& x:p)cin>>x;
  vector<vector<int>> E(m);
  for(auto& e:E){int k;cin>>k;e.resize(k);for(int& x:e)cin>>x;}
  if(!v||n<3||n>8)continue;
  int T=accumulate(p.begin(),p.end(),0);
  for(int crews:{1,2}){
   Schedule a{};iota(a.seq.begin(),a.seq.end(),0);
   vector<Schedule> S;vector<int> F(T+1);
   do{
    int freeAt[2]={0,0};
    for(int k=0;k<n;k++){
     int r=crews==2&&freeAt[1]<freeAt[0],j=a.seq[k];
     a.start[k]=freeAt[r];a.end[j]=(freeAt[r]+=p[j]);
    }
    a.value.assign(T+1,0);
    for(auto& e:E){int t=0;for(int j:e)t=max(t,a.end[j]);a.value[t]++;}
    for(int t=1;t<=T;t++){a.value[t]+=a.value[t-1];F[t]=max(F[t],a.value[t]);}
    S.push_back(a);
   }while(next_permutation(a.seq.begin(),a.seq.begin()+n));
   cout<<id<<","<<n<<","<<crews;
   int last=m;
   for(int h:{0,10,T}){
    vector<int> peak(S.size());
    for(int t=1;t<=T;t++){
     if(F[t]==0||t<=h)continue;
     for(size_t i=0,k;i<S.size();i=k){
      int l=lower_bound(S[i].start.begin(),S[i].start.begin()+n,t-h)-S[i].start.begin();
      int best=S[i].value[t];
      for(k=i+1;k<S.size()&&equal(S[i].seq.begin(),S[i].seq.begin()+l,S[k].seq.begin());k++)best=max(best,S[k].value[t]);
      for(size_t j=i;j<k;j++)peak[j]=max(peak[j],F[t]-best);
     }
    }
    int opt=*min_element(peak.begin(),peak.end());assert(opt<=last);last=opt;cout<<","<<opt;
   }
   assert(last==0);cout<<"\n";
  }
 }
}
