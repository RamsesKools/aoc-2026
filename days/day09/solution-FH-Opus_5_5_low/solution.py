import sys
S={'|':'NS','-':'EW','F':'SE','7':'SW','L':'NE','J':'NW'}
COST={'|':2,'-':3,'F':5,'7':7,'L':11,'J':13}
D={'N':(-1,0,'S'),'S':(1,0,'N'),'E':(0,1,'W'),'W':(0,-1,'E')}
def solve(text):
    g=text.split()
    H,W=len(g),len(g[0])
    c={(r,q):(set(S) if g[r][q]=='.' else ({g[r][q]} if g[r][q] in S else set())) for r in range(H) for q in range(W)}
    ch=True
    while ch:
        ch=False
        for (r,q),cs in c.items():
            if len(cs)<=1: continue
            new=set()
            for s in cs:
                ok=True
                for d,(dr,dq,o) in D.items():
                    n=c.get((r+dr,dq+q),set())
                    want=d in S[s]
                    if not any((o in S[t])==want for t in n) and (n or want): ok=False;break
                if ok: new.add(s)
            if new!=cs: c[(r,q)]=new; ch=True
    return sum(COST[next(iter(cs))]*(1+r+1000*q) for (r,q),cs in c.items() if len(cs)==1)
if __name__=='__main__':
    for ex,e in [("...#..\n......\nF...F.\nL..7..\n......\n...#..",290521),("F-7\n|#|\nL-J",50104),("..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n.....-...|\n..7#L..|..\n|.........\n..||..-.-.\n..........",1853455)]:
        print(solve(ex),e)
    print(solve(open('inputs/day09/puzzle_input.txt').read()))
