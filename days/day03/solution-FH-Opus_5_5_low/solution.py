import sys
def solve(t):
    g=[l for l in t.split("\n") if l]; H=len(g); W=len(g[0])
    c=0
    for r in range(H):
        for x in range(W):
            if g[r][x]!='#': continue
            for s in range(1,min(H-r,W-x)):
                if g[r][x+s]=='#' and g[r+s][x]=='#' and g[r+s][x+s]=='#': c+=1
    return c
if __name__=="__main__":
    p=sys.argv[1] if len(sys.argv)>1 else "inputs/day03/puzzle_input.txt"
    print(solve(open(p).read()))
