from pathlib import Path
import re
from fractions import Fraction

INPUT=Path(__file__).parents[3]/'inputs/day07/puzzle_input.txt'
ABS=re.compile(r'^([A-Z]+) is at (-?\d+),(-?\d+)$')
OFF=re.compile(r'^([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)$')
MID=re.compile(r'^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$')

def solve(lines,target):
 names=set();eq={0:[],1:[]}
 for line in lines:
  line=line.strip()
  m=ABS.match(line)
  if m:
   n,x,y=m.groups();names.add(n);eq[0].append((n,None,None,int(x)));eq[1].append((n,None,None,int(y)));continue
  m=OFF.match(line)
  if m:
   n,dx,dy,r=m.groups();names|={n,r};eq[0].append((n,r,None,int(dx)));eq[1].append((n,r,None,int(dy)));continue
  m=MID.match(line)
  if m:
   n,a,b=m.groups();names|={n,a,b};eq[0].append((n,a,b,None));eq[1].append((n,a,b,None));continue
 names.add(target)
 def get(axis):
  u=sorted(names);ix={n:i for i,n in enumerate(u)};rows=[]
  for n,a,b,c in eq[axis]:
   r=[Fraction(0)]*(len(u)+1)
   if a is None:r[ix[n]]=1;r[-1]=Fraction(c)
   elif b is None:r[ix[n]]=1;r[ix[a]]=-1;r[-1]=Fraction(c)
   else:r[ix[n]]=2;r[ix[a]]=-1;r[ix[b]]=-1
   rows.append(r)
  pr=0;piv=[]
  for col in range(len(u)):
   p=next((i for i in range(pr,len(rows)) if rows[i][col]),None)
   if p is None:continue
   rows[pr],rows[p]=rows[p],rows[pr];d=rows[pr][col];rows[pr]=[v/d for v in rows[pr]]
   for i in range(len(rows)):
    if i!=pr and rows[i][col]:
     f=rows[i][col];rows[i]=[rows[i][j]-f*rows[pr][j] for j in range(len(u)+1)]
   piv.append(col);pr+=1
  sol={n:Fraction(0) for n in u}
  for rr,col in enumerate(piv):sol[u[col]]=rows[rr][-1]
  return sol
 x=get(0);y=get(1);return x[target],y[target]

if __name__=='__main__':
 x,y=solve(INPUT.read_text().splitlines(),'SHOVEL');print(f'{x.numerator},{y.numerator}')
