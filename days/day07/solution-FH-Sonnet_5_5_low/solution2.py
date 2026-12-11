import re,pathlib
from fractions import Fraction as F
def solve_all(t):
    eqs=[]  # (dict var->coef, const) per coordinate: sum coef*var = const
    for l in t.strip().splitlines():
        m=re.match(r"(\w+) is at (-?\d+),(-?\d+)$",l)
        if m:eqs.append(({m[1]:1},(int(m[2]),int(m[3]))));continue
        m=re.match(r"(\w+) is ([+-]?\d+),([+-]?\d+) from (\w+)$",l)
        if m:
            d={m[1]:1};d[m[4]]=d.get(m[4],0)-1;eqs.append((d,(int(m[2]),int(m[3]))));continue
        m=re.match(r"(\w+) is between (\w+) and (\w+)$",l)
        if m:
            d={m[1]:2};
            for k in (m[2],m[3]):d[k]=d.get(k,0)-1
            eqs.append((d,(0,0)))
    res={}
    for c in (0,1):
        rows=[({k:F(v) for k,v in d.items() if v},F(k[c])) for d,k in eqs]
        piv={}
        for d,k in rows:
            for p,(pd,pk) in piv.items():
                if p in d:
                    f=d[p];
                    for x,v in pd.items():
                        d[x]=d.get(x,0)-f*v
                        if d[x]==0:del d[x]
                    k-=f*pk
            if not d:continue
            p=min(d);f=d[p];d={x:v/f for x,v in d.items()};k/=f
            for q,(qd,qk) in list(piv.items()):
                if p in qd:
                    g=qd[p]
                    for x,v in d.items():
                        qd[x]=qd.get(x,0)-g*v
                        if qd[x]==0:del qd[x]
                    piv[q]=(qd,qk-g*k)
            piv[p]=(d,k)
        for p,(d,k) in piv.items():
            if len(d)==1:res.setdefault(p,[None,None])[c]=k
    return res
r=solve_all(pathlib.Path("inputs/day07/puzzle_input.txt").read_text())
print(r.get('SHOVEL'),r.get('X'))
