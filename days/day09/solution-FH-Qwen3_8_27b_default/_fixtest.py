import sys, collections
sys.setrecursionlimit(100000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)

def build_fixed(data):
    raw=data.splitlines(); cols=max(len(l) for l in raw)
    grid=[list(l.ljust(cols)) for l in raw]
    part1_deduce(grid); rows=len(grid)
    vid=[[None]*cols for _ in range(rows)]; pos=[]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c]!='#': vid[r][c]=len(pos); pos.append([r,c,grid[r][c]])
    N=len(pos); ports=[[None]*4 for _ in range(N)]
    for i,(r,c,sh) in enumerate(pos):
        for di,d in enumerate(DIRS):
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]!='#': ports[i][di]=vid[nr][nc]
    free_set=set(i for i in range(N) if pos[i][2]=='.'); free=[i for i in free_set]
    # CORRECT forced computation
    forced=[]
    for i in range(N):
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or i>j: continue
            op=NEIGHBOR[d][2]  # direction from j to i
            if i in free_set and j in free_set: continue
            if i in free_set:
                on = op in CONNECTS[pos[j][2]]      # j fixed connects toward i
            elif j in free_set:
                on = d in CONNECTS[pos[i][2]]      # i fixed connects toward j
            else:
                on = (d in CONNECTS[pos[i][2]]) and (op in CONNECTS[pos[j][2]])
            if on: forced.append((i,j))
    need={i:2 for i in free}
    for i in free:
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or j in free_set: continue
            op=NEIGHBOR[d][2]
            # edge i(j)-j fixed: j fixed connects toward i iff op in CONNECTS[j]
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
    return grid,rows,cols,N,free_set,free,need,ff,forced,comps

for name,f,exp in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt',662985),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt',2663193)]:
    grid,rows,cols,N,free_set,free,need,ff,forced,comps=build_fixed(open(f).read())
    print(name,'N',N,'forced',len(forced),'sum(need)',sum(need.values()),'ff',len(ff),'(2ff=)',2*len(ff))
    nu=0
    for comp in comps:
        mset=set(comp); loc=[(a,b) for (a,b) in ff if a in mset and b in mset]; cn={v:need[v] for v in mset}
        sols=bmatch(cn,loc,cap=3)
        if not sols: print('  NO bmatch size',len(comp))
        elif len(sols)>1: nu+=1
    print(name,'comps',len(comps),'nonunique',nu)
