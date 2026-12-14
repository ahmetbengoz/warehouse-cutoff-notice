#define main search_program
#include "frontier.cpp"
#undef main
int main(){
 ifstream file("portfolio.csv");string line;getline(file,line);
 map<pair<int,int>,string> paths;
 while(getline(file,line)){
  replace(line.begin(),line.end(),',',' ');istringstream row(line);
  int id,mode,size,h;row>>id>>mode>>size>>h;
  if(mode!=1||h!=10||size<8)continue;
  double value;for(int j=4;j<20;j++)row>>value;
  string seq;int x;while(row>>x)seq.push_back(char(x));
  assert(int(seq.size())==size);paths[{id,mode}]=seq;
 }
 mt19937 rng(91417);int id,mode;
 cout<<"id,n,rep,notice10,notice5,notice0\n";
 while(cin>>id>>mode>>n>>m){
  p.resize(n);for(int& x:p)cin>>x;
  orders.resize(m);for(auto& e:orders){int k;cin>>k;e.resize(k);for(int& x:e)cin>>x;}
  if(mode!=1||n<8)continue;
  string seq=paths.at({id,mode});V planned=p;
  for(int rep=0;rep<=100;rep++){
   p=planned;
   if(rep)for(int& x:p)if(rng()<1073741824u)x+=2;
   T=accumulate(p.begin(),p.end(),0);F=oracle();
   cout<<id<<","<<n<<","<<rep;
   for(int h:{10,5,0}){H=h;cout<<","<<evaluate(seq);}
   cout<<"\n";
  }
 }
}
