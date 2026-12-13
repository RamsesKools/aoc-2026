import sys, collections
sys.setrecursionlimit(100000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)

def bmatch2(comp, need, loc, cap=2):
    L=len(loc)
    adj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(loc):
        adj[a].append((b,ei)); adj[b].append((a,ei))
    degc={v:0 for v in need}
    active={v:len(adj[v]) for v in need}  # remaining undecided edges incident to v
    on=[None]*L
    sols=[]
    def propagate():
        q=collections.deque(need)
        while q:
            v=q.popleft()
            oc=degc[v]; ac=active[v]; rem=need[v]-oc
            if rem<0 or rem>ac: return False
            if rem==0:
                # all undecided incident edges must be OFF
                for (j,ei) in adj[v]:
                    if on[ei] is None:
                        on[ei]=False; active[v]-=1; active[j]-=1; q.append(j)
            elif rem==ac and ac>0:
                for (j,ei) in adj[v]:
                    if on[ei] is None:
                        on[ei]=True; degc[v]+=1; degc[j]+=1; active[v]-=1; active[j]-=1; q.append(j)
        return True
    def search():
        if len(sols)>=cap: return
        if not propagate(): return
        be=None; bestkey=None
        for ei in range(L):
            if on[ei] is None:
                a,b=loc[ei]; key=min(active[a],active[b])
                if bestkey is None or key<bestkey:
                    bestkey=key; be=ei
        if be is None:
            if all(degc[v]==need[v] for v in need):
                sols.append(on[:])
            return
        a,b=loc[be]
        for val in (True,False):
            if val:
                if degc[a]>=need[a] or degc[b]>=need[b]: continue
                on[be]=True; degc[a]+=1; degc[b]+=1; active[a]-=1; active[b]-=1
                q=collections.deque([a,b])
                ok=propagate()
                if ok: search()
                active[a]+=1; active[b]+=1; degc[a]-=1; degc[b]-=1; on[be]=None
            else:
                if degc[a]+active[a]-1<need[a] or degc[b]+active[b]-1<need[b]: continue
                on[be]=False; active[a]-=1; active[b]-=1
                q=collections.deque([a,b])
                ok=propagate()
                if ok: search()
                active[a]+=1; active[b]+=1; on[be]=None
            if len(sols)>=cap: return
    search()
    return sols

for name,f in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt'),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt')]:
    data=open(f).read()
    raw=data.splitlines();cols=max(len(l) for l in raw);grid=[list(l.ljust(cols)) for l in raw];part1_deduce(grid);rows=len(grid)
    vid=[[None]*cols for _ in range(rows)];pos=[]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c]!='#': vid[r][c]=len(pos);pos.append([r,c,grid[r][c]])
    N=len(pos);ports=[[None]*4 for _ in range(N)]
    for i,(r,c,sh) in enumerate(pos):
        for di,d in enumerate(DIRS):
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]!='#': ports[i][di]=vid[nr][nc]
    free_set=set(i for i in range(N) if pos[i][2]=='.');free=[i for i in free_set]
    need={i:2 for i in free}
    for i in free:
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or j in free_set: continue
            op=NEIGHBOR[d][2]
            if op in CONNECTS[pos[j][2]]: need[i]-=1
    ff=[]
    for i in free:
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j in free_set and i<j: ff.append((i,j))
    adj=collections.defaultdict(set)
    for a,b in ff: adj[a].add(b);adj[b].add(a)
    seen=set();comps=[]
    for i in free:
        if i in seen: continue
        st=[i];seen.add(i);c=[]
        while st:
            x=st.pop();c.append(x)
            for y in adj[x]:
                if y not in seen: seen.add(y);st.append(y)
        comps.append(c)
    nnu=0
    for comp in comps:
        mset=set(comp)
        loc=[(a,b) for (a,b) in ff if a in mset and b in mset]
        sols=bmatch2(comp,need,loc,cap=3)
        if not sols: print(name,'NO bmatch size',len(comp),'need',dict(need))
        elif len(sols)>1: nnu+=1; print(name,'NONUNIQUE size',len(comp),len(sols))
    print(name,'done nonunique',nnu)
