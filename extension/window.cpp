// Evaluate published policies on restricted cutoff windows without retraining.
#define main search_program
#include "frontier.cpp"
#undef main
int main(){
 ifstream file("portfolio.csv");string line;getline(file,line);
 cout<<"id,mode,n,h,full,half,quarter,final15\n";
 int id,mode;
 while(cin>>id>>mode>>n>>m){
  p.resize(n);for(int& x:p)cin>>x;
  orders.resize(m);for(auto& e:orders){int k;cin>>k;e.resize(k);for(int& x:e)cin>>x;}
  T=accumulate(p.begin(),p.end(),0);F=oracle();
  for(int h:{0,10}){
   H=h;getline(file,line);replace(line.begin(),line.end(),',',' ');istringstream row(line);
   int i,k,size,lead;row>>i>>k>>size>>lead;
   assert(i==id&&k==mode&&size==n&&lead==h);
   double value;int peak=-1;for(int u=4;u<20;u++){row>>value;if(u==15)peak=int(value);}
   Mask s{};int start=0,base=0,nextJob;
   V loss(T+1,0);
   while(row>>nextJob){
    int stop=start+p[nextJob];s=add(s,nextJob);Gain g=residual(s);
    for(int t=start+h+1;t<=min(T,stop+h);t++)loss[t]=F[t]-(stop>t?base:g.v[t-stop]);
    base=g.v[0];start=stop;
   }
   assert(start==T&&*max_element(loss.begin(),loss.end())==peak);
   cout<<id<<","<<mode<<","<<n<<","<<h;
   for(int a:{0,(T+1)/2,(3*T+3)/4,max(0,T-15)})cout<<","<<*max_element(loss.begin()+a,loss.end());
   cout<<"\n";
  }
 }
}
