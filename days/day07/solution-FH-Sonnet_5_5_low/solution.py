import re,sys,pathlib
def solve(t,T='SHOVEL'):
    P={};R=[]
    for l in t.strip().splitlines():
        m=re.match(r"(\w+) is at (-?\d+),(-?\d+)$",l)
        if m:P[m[1]]=(int(m[2]),int(m[3]));continue
        m=re.match(r"(\w+) is ([+-]?\d+),([+-]?\d+) from (\w+)$",l)
        if m:R.append(('o',m[1],int(m[2]),int(m[3]),m[4]));continue
        m=re.match(r"(\w+) is between (\w+) and (\w+)$",l)
        if m:R.append(('b',m[1],m[2],m[3]))
    ch=True
    while ch and T not in P:
        ch=False
        for r in R:
            if r[1] in P:continue
            if r[0]=='o':
                # forward or backward
                if r[4] in P:
                    x,y=P[r[4]];P[r[1]]=(x+r[2],y+r[3]);ch=True
            else:
                if r[2] in P and r[3] in P:
                    a,b=P[r[2]],P[r[3]];P[r[1]]=((a[0]+b[0])/2,(a[1]+b[1])/2);ch=True
        # backward inference
        for r in R:
            if r[0]=='o' and r[1] in P and r[4] not in P:
                P[r[4]]=(P[r[1]][0]-r[2],P[r[1]][1]-r[3]);ch=True
            elif r[0]=='b':
                k=[n for n in r[1:] if n in P]
                if len(k)==2:
                    z,o=(r[1],[n for n in r[2:] if n not in P]) if False else (None,None)
                    if r[1] in P:
                        u=[n for n in r[2:] if n not in P]
                        if u:
                            v=[n for n in r[2:] if n in P][0]
                            P[u[0]]=(2*P[r[1]][0]-P[v][0],2*P[r[1]][1]-P[v][1]);ch=True
    if T not in P:
        for r in R:
            if r[0]=='b' and T in r[2:]:
                for q in R:
                    if q is not r and q[0]=='b' and q[1]==r[1]:
                        o=[n for n in r[2:] if n!=T][0]
                        if o in q[2:]:
                            u=[n for n in q[2:] if n!=o][0]
                            if u in P:return P[u]
    return P.get(T)
if __name__=="__main__":
    t=pathlib.Path("inputs/day07/puzzle_input.txt").read_text()
    print(solve(t));print(solve(t,"X"))
