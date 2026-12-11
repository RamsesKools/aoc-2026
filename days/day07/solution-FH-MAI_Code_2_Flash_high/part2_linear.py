import re
from fractions import Fraction

lines=open('inputs/day07/puzzle_input.txt').read().splitlines()
AT=re.compile(r'^(.+?) is at ([+-]?\d+),([+-]?\d+)$')
FR=re.compile(r'^(.+?) is ([+-]?\d+),([+-]?\d+) from (.+)$')
BE=re.compile(r'^(.+?) is between (.+) and (.+)$')
names=set(); rows=[]
for line in lines:
    m=AT.fullmatch(line)
    if m:
        names.add(m.group(1)); rows.append(('at',m.group(1),int(m.group(2)),int(m.group(3))))
    else:
        m=FR.fullmatch(line)
        if m:
            names.update((m.group(1),m.group(4))); rows.append(('from',m.group(1),m.group(4),int(m.group(2)),int(m.group(3))))
        else:
            m=BE.fullmatch(line)
            names.update((m.group(1),m.group(2),m.group(3))); rows.append(('between',m.group(1),m.group(2),m.group(3)))
names=sorted(names); ix={n:i for i,n in enumerate(names)}

def solve_axis(axis):
    a=[]
    for row in rows:
        r=[Fraction(0) for _ in names]
        if row[0]=='at':
            r[ix[row[1]]]=1; rhs=Fraction(row[2+axis])
        elif row[0]=='from':
            r[ix[row[1]]]=1; r[ix[row[2]]]=-1
            rhs=Fraction(row[3+axis])
        else:
            r[ix[row[1]]]=2; r[ix[row[2]]]=-1; r[ix[row[3]]]=-1
            rhs=Fraction(0)
        a.append(r+[rhs])

    col=0
    pivots=[]
    for rr in range(len(a)):
        while col<len(names) and not any(a[r][col] for r in range(rr,len(a))): col+=1
        if col==len(names): break
        pivot=next(r for r in range(rr,len(a)) if a[r][col])
        a[rr],a[pivot]=a[pivot],a[rr]
        pv=a[rr][col]
        a[rr]=[v/pv for v in a[rr]]
        for r in range(len(a)):
            if r!=rr and a[r][col]:
                f=a[r][col]
                a[r]=[a[r][c]-f*a[rr][c] for c in range(len(names)+1)]
        pivots.append(col); col+=1

    inconsistent=[r for r in range(len(a)) if all(v==0 for v in a[r][:len(names)]) and a[r][-1]!=0]
    rank=len(pivots)
    free=[i for i in range(len(names)) if i not in pivots]

    particular=[Fraction(0) for _ in names]
    for r,c in enumerate(pivots):
        particular[c]=a[r][-1]
    return rank,free,particular

for axis in (0,1):
    rank,free,particular=solve_axis(axis)
    print('axis',axis,'rank',rank,'free_count',len(free))
    for name in ('X','TBMM','CVJS','WNBTKP','SHOVEL'):
        i=names.index(name)
        print(name,particular[i])
