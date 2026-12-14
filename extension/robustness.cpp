#define main original_main
#include "frontier.cpp"
#undef main
int main(){
 int id,v;
 while(cin>>id>>v>>n>>m){
  p.resize(n);for(int& x:p){cin>>x;assert(x>=4);}
  T=accumulate(p.begin(),p.end(),0);orders.resize(m);freq.assign(n,0);
  for(auto& e:orders){int k;cin>>k;e.resize(k);for(int& x:e){cin>>x;freq[x]++;}}
  F=oracle();
  for(int h:{0,10}){
   H=h;alternate=false;
   State seed=min({greedy(0),greedy(1),greedy(2)});
   auto a=beam(8),b=beam(32),c=beam(32,true);
   State best=min({seed,a.second,b.second,c.second});
   int L=max({a.first,b.first,c.first});
   assert(evaluate(best.seq)==best.r&&L<=best.r);
   H=10;int replay=evaluate(best.seq);H=h;
   cout<<id<<","<<v<<","<<h<<","<<L<<","<<best.r<<","<<replay;
   if(!v){
    auto d=beam(8,true);
    alternate=true;auto e=beam(32),f=beam(32,true);
    cout<<","<<min({seed.r,a.second.r,d.second.r})<<","<<min({seed.r,b.second.r,c.second.r})<<","<<min({seed.r,e.second.r,f.second.r});
   }else cout<<",,,";
   cout<<"\n";
  }
 }
}
