import sys,os
D={'|':"UD",'-':"LR",'F':"DR",'7':"DL",'L':"UR",'J':"UL"}
W={'|':2,'-':3,'F':5,'7':7,'L':11,'J':13}
V={'U':(-1,0),'D':(1,0),'L':(0,-1),'R':(0,1)}
O={'U':'D','D':'U','L':'R','R':'L'}
def solve(t):
    g=t.split('\n'); g=[r for r in g if r]
    H=len(g);Wd=len(g[0])
    c={}
    for i in range(H):
        for j in range(Wd):
            ch=g[i][j]
            c[i,j]=set(D) if ch=='.' else ({ch} if ch in D else {'#'})
    def con(s,d): return s!='#' and d in D[s]
    ch=True
    while ch:
        ch=False
        for (i,j),S in c.items():
            if S=={'#'}: continue
            for s in list(S):
                ok=True
                for d,(a,b) in V.items():
                    n=c.get((i+a,j+b))
                    if n is None: n={'#'}
                    if con(s,d): ok=any(con(m,O[d]) for m in n)
                    else: ok=any(not con(m,O[d]) for m in n)
                    if not ok:break
                if not ok: S.discard(s);ch=True
    tot=0
    for (i,j),S in c.items():
        if len(S)==1:
            s=next(iter(S))
            if s!='#': tot+=W[s]*(1+i+1000*j)
    return tot
if __name__=="__main__":
    ex=["...#..\n......\nF...F.\nL..7..\n......\n...#..","F-7\n|#|\nL-J","..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n.....-...|\n..7#L..|..\n|.........\n..||..-.-.\n.........."]
    for e in ex: print(solve(e))
    print(solve(open(os.path.join(os.path.dirname(__file__),"../../../inputs/day09/puzzle_input.txt")).read()))
