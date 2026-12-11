import sys
def solve(t):
    g=[l for l in t.split("\n") if l]
    S={(r,c) for r,l in enumerate(g) for c,ch in enumerate(l) if ch=='#'}
    n=0
    for (r,c) in S:
        for (r2,c2) in S:
            a=r2-r; b=c2-c
            if a>0 and b>=0:
                # side vector (a,b), perp (-b,a)
                if (r-b,c+a) in S and (r2-b,c2+a) in S: n+=1
    return n
if __name__=="__main__":
    p=sys.argv[1] if len(sys.argv)>1 else "inputs/day03/puzzle_input.txt"
    print(solve(open(p).read()))
