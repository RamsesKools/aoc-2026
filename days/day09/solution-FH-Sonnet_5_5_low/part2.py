import sys,os
sys.setrecursionlimit(100000)
W={'|':2,'-':3,'F':5,'7':7,'L':11,'J':13}
DIRS={'U':(-1,0),'D':(1,0),'L':(0,-1),'R':(0,1)}
SH={frozenset('UD'):'|',frozenset('LR'):'-',frozenset('DR'):'F',frozenset('DL'):'7',frozenset('UR'):'L',frozenset('UL'):'J'}
CH={'|':'UD','-':'LR','F':'DR','7':'DL','L':'UR','J':'UL'}
def solve(t):
    g=[r for r in t.split('\n') if r];H=len(g);Wd=len(g[0])
    cells=[(i,j) for i in range(H) for j in range(Wd) if g[i][j]!='#']
    # edge key: frozenset of two cells; state dict
    def nb(c):
        i,j=c
        for d,(a,b) in DIRS.items():
            yield (i+a,j+b)
    cs=set(cells)
    E={}
    for c in cells:
        for n in nb(c):
            if n in cs: E[frozenset((c,n))]=None
    # edges absent => 0
    inc={c:[frozenset((c,n)) for n in nb(c) if n in cs] for c in cells}
    st=dict.fromkeys(E)
    def setE(s,e,v,q):
        if s[e] is None: s[e]=v;q.extend(e)
        elif s[e]!=v: return False
        return True
    def prop(s,q):
        while q:
            c=q.pop()
            es=inc[c];o=sum(s[e]==1 for e in es);u=[e for e in es if s[e] is None]
            if o>2 or o+len(u)<2: return False
            if o==2:
                for e in u:
                    if not setE(s,e,0,q):return False
            elif o+len(u)==2:
                for e in u:
                    if not setE(s,e,1,q):return False
        return True
    def init():
        s=dict(st);q=[]
        for c in cells:
            ch=g[c[0]][c[1]]
            if ch in CH:
                want={(c[0]+DIRS[d][0],c[1]+DIRS[d][1]) for d in CH[ch]}
                for e in inc[c]:
                    n=next(iter(e-{c}))
                    if not setE(s,e,1 if n in want else 0,q):return None
                if any(w not in cs for w in want):return None
            q.append(c)
        return s if prop(s,q) else None
    def cyc_ok(s):
        adj={}
        for e,v in s.items():
            if v==1:
                a,b=tuple(e);adj.setdefault(a,[]).append(b);adj.setdefault(b,[]).append(a)
        seen=set()
        for c in adj:
            if c in seen:continue
            comp=[c];seen.add(c);k=0;closed=True
            while k<len(comp):
                x=comp[k];k+=1
                if len(adj[x])<2:closed=False
                for y in adj[x]:
                    if y not in seen:seen.add(y);comp.append(y)
            if closed and len(comp)<len(cells):return False
        return True
    def dfs(s):
        if not cyc_ok(s):return None
        u=[e for e,v in s.items() if v is None]
        if not u:return s
        e=u[0]
        for v in (1,0):
            s2=dict(s);q=[];s2[e]=v;q=list(e)
            if prop(s2,q):
                r=dfs(s2)
                if r:return r
        return None
    s=init();r=dfs(s)
    tot=0
    for c in cells:
        ds=set()
        for e in inc[c]:
            if r[e]==1:
                n=next(iter(e-{c}))
                ds.add([d for d,(a,b) in DIRS.items() if (c[0]+a,c[1]+b)==n][0])
        tot+=W[SH[frozenset(ds)]]*(1+c[0]+1000*c[1])
    return tot
if __name__=="__main__":
    print(solve("F-7#F7\nL.....\nF..JF.\nL..7..\nF.....\nL-J#LJ"))
    print(solve("..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n.....-...|\n..7#L..|..\n|.........\n..||..-.-.\n.........."))
    print(solve(open(os.path.join(os.path.dirname(__file__),"../../../inputs/day09/puzzle_input.txt")).read()))
