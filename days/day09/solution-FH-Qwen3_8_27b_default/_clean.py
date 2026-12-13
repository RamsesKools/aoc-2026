import sys, collections
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)

def build(data):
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
    free=[i for i in range(N) if pos[i][2]=='.']
    free_set=set(free)
    need={i:2 for i in free}
    for i in free:
        for di in range(4):
            j=ports[i][di]
            if j is None or j in free_set: continue
            op=NEIGHBOR[DIRS[di]][2]
            if op in CONNECTS[pos[j][2]]: need[i]-=1
    ff=[]
    for i in free:
        for di in range(4):
            j=ports[i][di]
            if j in free_set and i<j: ff.append((i,j))
    return grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff

def propagate(need,ff,free_set,ports,grid):
    # active edge vars; on/off
    M=len(ff)
    active=[True]*M; on=[None]*M
    # adjacency free vertices
    adj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(ff):
        adj[a].append((b,ei));adj[b].append((a,ei))
    # vertex need and active count
    vneed={i:need[i] for i in free_set}
    q=collections.deque()
    for i in free_set:
        q.append(i)
    # process: a vertex forces its active edges when vneed==0 (all off) or == active-count (all on)
    while q:
        i=q.popleft()
        ac=sum(1 for (j,ei) in adj[i] if active[ei])
        nc=sum(1 for (j,ei) in adj[i] if not active[ei] and on[ei])
        rem=vneed[i]-nc
        if rem<0 or rem>ac:
            return None  # contradiction
        if rem==0:
            for (j,ei) in adj[i]:
                if active[ei]:
                    active[ei]=False; on[ei]=False; q.append(j)
        elif rem==ac and ac>0:
            for (j,ei) in adj[i]:
                if active[ei]:
                    active[ei]=False; on[ei]=True; q.append(j)
    und=0
    for ei in range(M):
        if active[ei]: und+=1
    return und, on, active

for name,f in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt'),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt'),('real','inputs/day09/puzzle_input.txt')]:
    grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(open(f).read())
    res=propagate(need,ff,free_set,ports,grid)
    if res is None:
        print(name,'CONTRADICTION in propagation')
    else:
        und,on,active=res
        print(name,'undetermined edges:',und,'of',len(ff))
