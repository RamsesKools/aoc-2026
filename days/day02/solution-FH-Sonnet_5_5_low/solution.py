import sys,pathlib
def solve(p):
    pos=0;t=0
    for c in p:
        i="roygbv".index(c)
        d=(i-pos)%6 or 6
        t+=d;pos=i
    return t
for p,e in [("obbvb",16),("roygbv",11),("vbgyor",30),("vvvvvv",35)]:
    assert solve(p)==e
print(solve(pathlib.Path("inputs/day02/puzzle_input.txt").read_text().strip()))

def solve2(p):
    cnt=[p.count(c) for c in "roygbv"]
    pos=0;t=0
    for _ in range(len(p)):
        best=max((i for i in range(6) if cnt[i]),key=lambda i:(i-pos)%6 or 6)
        t+=(best-pos)%6 or 6;cnt[best]-=1;pos=best
    return t
for p,e in [("rybryb",32),("vrvbvg",33),("groovyyoyo",55),("roygbvroygbvroygbv",103)]:
    assert solve2(p)==e,(p,solve2(p))
print(solve2(pathlib.Path("inputs/day02/puzzle_input.txt").read_text().strip()))
