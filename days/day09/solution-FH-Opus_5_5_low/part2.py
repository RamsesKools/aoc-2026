import sys
sys.setrecursionlimit(100000)
from solution import S,COST
def solve(text):
    g=text.split();H,W=len(g),len(g[0])
    cells=[(r,q) for r in range(H) for q in range(W) if g[r][q]!='#']
    cs=set(cells)
    E={}  # edge key frozenset -> None/0/1
    adj={c:[] for c in cells}
    for (r,q) in cells:
        for n in [(r+1,q),(r,q+1)]:
            if n in cs:
                k=((r,q),n);E[k]=None;adj[(r,q)].append(k);adj[n].append(k)
    dirs={'N':(-1,0),'S':(1,0),'E':(0,1),'W':(0,-1)}
    init=[]
    for (r,q) in cells:
        t=g[r][q]
        if t in S:
            for d,(dr,dq) in dirs.items():
                n=(r+dr,q+dq);k=((r,q),n) if ((r,q),n) in E else (n,(r,q))
                if d in S[t]:
                    if k not in E: return None
                    init.append((k,1))
                elif k in E: init.append((k,0))
    # union-find for path endpoints: partner of endpoint
    def run():
        trail=[];partner={}  # endpoint -> other endpoint of path
        oncount=[0]
        def setv(k,v,stack):
            if E[k] is not None: return E[k]==v
            if v==1:
                a,b=k
                pa=partner.get(a,a);pb=partner.get(b,b)
                if pa==b:  # closes loop
                    if oncount[0]+1!=len(cells): return False
                trail.append(('p',dict_snapshot(a,b,pa,pb)))
                for x in (a,b,pa,pb): partner.pop(x,None)
                if pa!=b: partner[pa]=pb;partner[pb]=pa
                oncount[0]+=1
            E[k]=v;trail.append(('e',k));stack.extend(k);return True
        def dict_snapshot(*xs):
            return {x:partner.get(x) for x in xs}
        def undo(n):
            while len(trail)>n:
                t,x=trail.pop()
                if t=='e':
                    if E[x]==1: oncount[0]-=1
                    E[x]=None
                else:
                    for kk,vv in x.items():
                        if vv is None: partner.pop(kk,None)
                        else: partner[kk]=vv
        def prop(stack):
            while stack:
                c=stack.pop()
                on=sum(1 for k in adj[c] if E[k]==1);un=[k for k in adj[c] if E[k] is None]
                if on>2 or on+len(un)<2: return False
                if on==2:
                    for k in un:
                        if not setv(k,0,stack): return False
                elif on+len(un)==2:
                    for k in un:
                        if not setv(k,1,stack): return False
                # loop-avoid: unknown edge whose ends are path endpoints of same path
                for k in [k for k in adj[c] if E[k] is None]:
                    a,b=k
                    if partner.get(a)==b and oncount[0]+1!=len(cells):
                        if not setv(k,0,stack): return False
            return True
        st=[]
        for k,v in init:
            if not setv(k,v,st): return None
        if not prop(st+cells): return None
        def dfs():
            best=None;bn=9
            for c in cells:
                un=[k for k in adj[c] if E[k] is None]
                if un and len(un)<bn: best,bn=un[0],len(un)
                if bn==1: break
            if best is None: return oncount[0]==len(cells)
            for v in (1,0):
                n=len(trail);s=[]
                if setv(best,v,s) and prop(s) and dfs(): return True
                undo(n)
            return False
        return dfs()
    if not run(): return None
    tot=0
    for (r,q) in cells:
        ds=''
        for d,(dr,dq) in dirs.items():
            n=(r+dr,q+dq);k=((r,q),n) if ((r,q),n) in E else (n,(r,q))
            if E.get(k)==1: ds+=d
        sh=[s for s in S if set(S[s])==set(ds)][0]
        tot+=COST[sh]*(1+r+1000*q)
    return tot
ex1="F-7#F7\nL.....\nF..JF.\nL..7..\nF.....\nL-J#LJ"
ex2="F7F-.....7\n|||F..|L..\n..||FJL-..\n...LJF-..J\nL..7#L..-7\nF..JF-.F7|\n|F7#L..|||\n|||F...JLJ\n||||..---7\nLJLJL----J"
print(solve(ex1),662985);print(solve(ex2),2663193)
print(solve(open('inputs/day09/puzzle_input.txt').read()))
