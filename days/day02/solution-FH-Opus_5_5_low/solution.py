import sys
C="roygbv"
def part1(p):
    pos=0;t=0
    for ch in p.strip():
        d=(C.index(ch)-pos)%6 or 6
        t+=d;pos=(pos+d)%6
    return t
def part2(p):
    from collections import Counter
    c=Counter(p.strip());pos=0;t=0
    for _ in range(sum(c.values())):
        best=max((k for k in C if c[k]),key=lambda k:(C.index(k)-pos)%6 or 6)
        d=(C.index(best)-pos)%6 or 6
        c[best]-=1;t+=d;pos=(pos+d)%6
    return t
if __name__=="__main__":
    for ex,w in [("obbvb",16),("roygbv",11),("vbgyor",30),("vvvvvv",35)]: assert part1(ex)==w,ex
    for ex,w in [("rybryb",32),("vrvbvg",33),("groovyyoyo",55),("roygbvroygbvroygbv",103)]: assert part2(ex)==w,ex
    d=open(sys.argv[1] if len(sys.argv)>1 else "inputs/day02/puzzle_input.txt").read()
    print(part1(d)); print(part2(d))
    #open(sys.argv[1] if len(sys.argv)>1 else "inputs/day02/puzzle_input.txt").read()))
