from pathlib import Path
import subprocess,random
front=Path('../extension/frontier.cpp').read_text().replace('long long,3>','long long,4>').replace('192','256')
cert=Path('../cert/calendar.cpp').read_text().split('int main(){')[0].replace('#include "../extension/frontier.cpp"',front).replace('192','256').replace('Gain gain(Mask a){','long long calls=0;\nGain gain(Mask a){calls++;')
Path('wide.tmp.cpp').write_text(cert+'Clock::time_point boundStart; double ms;int high,low;\n'+Path('width.cpp').read_text())
subprocess.run(['g++','-std=c++17','-O3','wide.tmp.cpp','-o','wide'],check=True)
r=random.Random(43751)
with open('width.csv','w') as f:
 for n in (16,24,32,50,100,150,200):
  for rep in range(5):
   line=' '.join(map(str,[n,rep,*[r.randint(4,12) for _ in range(n)],*[r.randint(1,4) for _ in range(n)],*[r.randint(1,5) for _ in range(n//2)]]))
   rows=subprocess.check_output(['./wide'],input=line,text=True).splitlines()
   if n==16 and rep==0:print(rows[0],file=f)
   for x in rows[1:]:print(x,file=f)
   f.flush()
