exec(open('days/day07/solution-FH-MAI_Code_2_Flash_low/solution.py').read().split('if __name__')[0])
from fractions import Fraction
lines=INPUT.read_text().splitlines(); names=set();eq={0:[],1:[]}
for line in lines:
 m=ABS.match(line)
 if m:n,x,y=m.groups();names.add(n);eq[0].append((n,None,None,int(x)));eq[1].append((n,None,None,int(y)));continue
 m=OFFSET.match(line)
 if m:n,dx,dy,r=m.groups();names|={n,r};eq[0].append((n,r,None,int(dx)));eq[1].append((n,r,None,int(dy)));continue
 m=MID.match(line)
 if m:n,a,b=m.groups();names|={n,a,b};eq[0].append((n,a,b,None));eq[1].append((n,a,b,None))
names.add('X')
for axis in (0,1):
 unk=sorted(names);ix={n:i for i,n in enumerate(unk)};rows=[]
 for n,a,b,c in eq[axis]:
  row=[Fraction(0)]*(len(unk)+1);row[ix[n]]+=1
  if a is None:row[-1]+=c
  elif b is None:row[ix[a]]-=1;row[-1]+=c
  else:row[ix[n]]-=2;row[ix[a]]+=1;row[ix[b]]+=1
  rows.append(row)
 pr=0;piv=[]
 for col in range(len(unk)):
  p=next((r for r in range(pr,len(rows)) if rows[r][col]),None)
  if p is None:continue
  rows[pr],rows[p]=rows[p],rows[pr];d=rows[pr][col];rows[pr]=[v/d for v in rows[pr]]
  for r in range(len(rows)):
   if r!=pr and rows[r][col]:
    f=rows[r][col];rows[r]=[rows[r][c]-f*rows[pr][c] for c in range(len(unk)+1)]
  piv.append(col);pr+=1
 xi=ix['X'];r=next(r for r in range(len(rows)) if rows[r][xi])
 free=[i for i in range(len(unk)) if i not in piv]
 coeff=[(unk[i],rows[r][i]) for i in free if rows[r][i]]
 print(axis,'X=',rows[r][-1],'+ dependencies',coeff[:10],'count',len(coeff))
