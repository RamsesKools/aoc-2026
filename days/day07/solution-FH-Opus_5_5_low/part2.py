import re
from fractions import Fraction as F
from pathlib import Path

def solve(text, target="X"):
    eqs=[]  # (coeffs dict, cx, cy): sum coeff*name = (cx,cy)
    for line in text.strip().splitlines():
        if m:=re.fullmatch(r"(\w+) is at (-?\d+),(-?\d+)",line): eqs.append(({m[1]:F(1)},F(m[2]),F(m[3])))
        elif m:=re.fullmatch(r"(\w+) is ([+-]\d+),([+-]\d+) from (\w+)",line):
            d={m[1]:F(1)}; d[m[4]]=d.get(m[4],0)-1; eqs.append((d,F(m[2]),F(m[3])))
        elif m:=re.fullmatch(r"(\w+) is between (\w+) and (\w+)",line):
            d={m[1]:F(2)}
            for n in (m[2],m[3]): d[n]=d.get(n,0)-1
            eqs.append((d,F(0),F(0)))
        else: raise ValueError(line)
    # Gaussian elimination (sparse)
    piv={}  # var -> (row dict, cx, cy) normalized with coeff 1 on var
    for d,cx,cy in eqs:
        d=dict(d)
        for v in list(d):
            pass
        changed=True
        while True:
            hit=[v for v in d if v in piv and d[v]!=0]
            if not hit: break
            v=hit[0]; c=d[v]; r,px,py=piv[v]
            for k,a in r.items(): d[k]=d.get(k,0)-c*a
            cx-=c*px; cy-=c*py
            d={k:a for k,a in d.items() if a!=0}
        if not d:
            assert cx==0 and cy==0, "inconsistent"; continue
        v=next(iter(d)); c=d[v]
        d={k:a/c for k,a in d.items()}; cx/=c; cy/=c
        # back-substitute into existing pivots
        for u,(r,px,py) in list(piv.items()):
            if v in r:
                a=r[v]; nr=dict(r)
                for k,b in d.items(): nr[k]=nr.get(k,0)-a*b
                piv[u]=({k:b for k,b in nr.items() if b!=0},px-a*cx,py-a*cy)
        piv[v]=(d,cx,cy)
    r,x,y=piv[target]
    assert len(r)==1, r
    return f"{F(x)},{F(y)}"

if __name__=="__main__":
    t=Path(__file__).parents[3].joinpath("inputs/day07/puzzle_input.txt").read_text()
    print(solve(t,"SHOVEL")); print(solve(t))
