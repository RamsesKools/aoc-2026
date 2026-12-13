import sys, collections, time
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)

def analyze(data):
    raw=data.splitlines(); cols=max(len(l) for l in raw); grid=[list(l.ljust(cols)) for l in raw]; part1_deduce(grid); rows=len(grid)
    vid=[[None]*cols for _ in range(rows)];pos=[]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c]!='#': vid[r][c]=len(pos);pos.append([r,c,grid[r][c]])
    N=len(pos);ports=[[None]*4 for _ in range(N)]
    for i,(r,c,sh) in enumerate(pos):
        for di,d in enumerate(DIRS):
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]!='#': ports[i][di]=vid[nr][nc]
    free_set=set(i for i in range(N) if pos[i][2]=='.')
    need={i:2 for i in free_set}
    for i in free_set:
        for di in range(4):
            j=ports[i][di]
            if j is None or j in free_set: continue
            op=NEIGHBOR[DIRS[di]][2]
            if op in CONNECTS[pos[j][2]]: need[i]-=1
    ff=[]
    for i in free_set:
        for di in range(4):
            j=ports[i][di]
            if j in free_set and i<j: ff.append((i,j))
    comp=collections.defaultdict(set)
    for a,b in ff: comp[a].add(b);comp[b].add(a)
    seen=set();comps=[]
    for i in free_set:
        if i in seen: continue
        st=[i];seen.add(i);c=[]
        while st:
            x=st.pop();c.append(x)
            for y in comp[x]:
                if y not in seen: seen.add(y);st.append(y)
        comps.append(c)
    return grid,rows,cols,vid,pos,N,ports,free_set,need,ff,comps

# backtracking per component with propagation
def solve_comp(members, need, ff, ports, free_set, cap=2):
    mset=set(members)
    loc=[(a,b) for (a,b) in ff if a in mset and b in mset]
    adj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(loc):
        adj[a].append((b,ei));adj[b].append((a,ei))
    M=len(loc)
    on=[False]*M
    active=[True]*M
    cnt=[0]
    # worklist propagation
    def propagate():
        # returns False if contradiction; force edges
        changed=True
        # recompute need/avail per vertex each round
        need_left={i:need[i] for i in members}
        avail={i:len(adj[i]) for i in members}
        # We'll iterate
        q=collections.deque([i for i in members])
        while q:
            i=q.popleft()
            # count active and on
            ac=0; onc=0
            for (j,ei) in adj[i]:
                if active[ei]:
                    ac+=1
                    if on[ei]: onc+=1
            nl=need_left[i]-onc
            if nl<0 or nl>ac:
                return False
            if nl==0:
                forced=False
                for (j,ei) in adj[i]:
                    if active[ei]:
                        active[ei]=False; on[ei]=False; forced=True
                        q.append(j)
                if forced: pass
            elif nl==ac:
                forced=False
                for (j,ei) in adj[i]:
                    if active[ei]:
                        active[ei]=False; on[ei]=True; forced=True
                        q.append(j)
                if forced: pass
        # check final: every vertex degree == need
        for i in members:
            deg=sum(1 for (j,ei) in adj[i] if on[ei])
            if deg!=need[i]:
                # not all decided? if some active remain -> not leaf
                pass
        return True
    def solve():
        if cnt[0]>=cap: return
        # find active edge to branch on (any active edge)
        be=None
        # choose vertex with fewest active, branch its first active edge
        bestv=None;bestac=999
        for i in members:
            ac=sum(1 for (j,ei) in adj[i] if active[ei])
            if 0<ac<bestac: bestac=ac;bestv=i
        if bestv is None:
            # no active edges: check degrees
            ok=True
            for i in members:
                deg=sum(1 for (j,ei) in adj[i] if on[ei])
                if deg!=need[i]: ok=False;break
            if ok: cnt[0]+=1
            return
        # propagate first
        # branch on one active edge incident to bestv
        for (j,ei) in adj[bestv]:
            if not active[ei]: continue
            # try ON
            save_active=[active[ei] for ei in range(M)]
            save_on=[on[ei] for ei in range(M)]
            # set on
            active[ei]=False; on[ei]=True
            ok=propagate()
            if ok:
                # check leaf
                # if no active edges remain, count
                # propagate may have left undetermined -> need to continue; but our propagate only forces 0/act.
                # Determine undetermined
                und=any(active[e] for e in range(M))
                if und:
                    solve()
                else:
                    for i in members:
                        deg=sum(1 for (j,e2) in adj[i] if on[e2])
                        if deg!=need[i]: ok=False;break
                    if ok: cnt[0]+=1
            active[:]=save_active; on[:]=save_on
            # try OFF
            active[ei]=False; on[ei]=False
            ok=propagate()
            if ok:
                und=any(active[e] for e in range(M))
                if und:
                    solve()
                else:
                    for i in members:
                        deg=sum(1 for (j,e2) in adj[i] if on[e2])
                        if deg!=need[i]: ok=False;break
                    if ok: cnt[0]+=1
            active[:]=save_active; on[:]=save_on
            return
    solve()
    return cnt[0]

for name,f in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt'),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt')]:
    grid,rows,cols,vid,pos,N,ports,free_set,need,ff,comps=analyze(open(f).read())
    print(name,'comps',len(comps))
    for c in comps:
        n=solve_comp(c,need,ff,ports,free_set)
        print('  comp size',len(c),'solutions',n)
