import sys, collections, time
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
data=open('inputs/day09/puzzle_input.txt').read()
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
# free-free edges per component
ff=[]
for i in free_set:
    for di in range(4):
        j=ports[i][di]
        if j in free_set and i<j: ff.append((i,j))
comp=collections.defaultdict(set)
for a,b in ff:
    comp[a].add(b);comp[b].add(a)
# components
seen=set();comps=[]
for i in free_set:
    if i in seen: continue
    st=[i];seen.add(i);c=[]
    while st:
        x=st.pop();c.append(x)
        for y in comp[x]:
            if y not in seen: seen.add(y);st.append(y)
    comps.append(c)
print('num components',len(comps))
# For each component solve degree-2 subproblem with backtracking (count solutions, cap)
def solve_comp(members, need, edges_local):
    # edges_local: list of (a,b) within component; adjacency
    mset=set(members)
    adj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(edges_local):
        adj[a].append((b,ei));adj[b].append((a,ei))
    avail={i:len(adj[i]) for i in members}
    on=[False]*len(edges_local)
    cnt=[0]; cap=[10]
    def rec(need_left):
        if cnt[0]>=cap[0]: return
        # find a vertex with constraint: need_left==0 -> all its active edges off; need_left==avail -> all on
        forced=None
        # pick vertex with smallest avail among those where need_left forces
        best=None
        for i in members:
            # count active incident
            activec=sum(1 for (j,ei) in adj[i] if not on[ei])
            nl=need_left[i]
            if nl<0 or nl>activec: return
            if nl==0 or nl==activec:
                if best is None or activec<best[1]:
                    best=(i,activec,nl==0)
        if best is None:
            # all determined; check each vertex degree exactly
            for i in members:
                deg=sum(1 for (j,ei) in adj[i] if on[ei])
                if deg!=need[i]: return
            cnt[0]+=1
            return
        i,activec,isoff=best
        for (j,ei) in adj[i]:
            if on[ei]: continue
            if isoff:
                on[ei]=False
                rec(need_left)
            else:
                on[ei]=True
                nl2=dict(need_left); nl2[i]-=1; nl2[j]-=1
                rec(nl2)
                nl2[i]+=1; nl2[j]+=1
            on[ei]=False
    nl={i:need[i] for i in members}
    rec(nl)
    return cnt[0]
total_solutions=0
mult=0
t0=time.time()
for idx,c in enumerate(comps):
    mset=set(c)
    loc=[e for e in ff if (e[0] in mset and e[1] in mset)]
    n=solve_comp(c, need, loc)
    if n>1: mult+=1
    total_solutions+=n
    if time.time()-t0>30:
        print('time limit', idx, '/', len(comps)); break
print('components with >1 solution:', mult, 'of', len(comps))
print('total solution count (capped):', total_solutions)
