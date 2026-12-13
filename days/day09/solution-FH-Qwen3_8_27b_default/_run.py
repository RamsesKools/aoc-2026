import sys, collections, time
sys.setrecursionlimit(1000000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_global4.py').read().split('for name,f')[0])

def finish(data, res):
    raw=data.splitlines(); cols=max(len(l) for l in raw); grid=[list(l.ljust(cols)) for l in raw]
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
    ff=[]
    for i in free:
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j in free_set and i<j: ff.append((i,j))
    full_on=set()
    for i in range(N):
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or i>j: continue
            op=NEIGHBOR[d][2]
            if i in free_set and j in free_set: continue
            if i in free_set: on=op in CONNECTS[pos[j][2]]
            elif j in free_set: on=d in CONNECTS[pos[i][2]]
            else: on=(d in CONNECTS[pos[i][2]]) and (op in CONNECTS[pos[j][2]])
            if on: full_on.add(frozenset((i,j)))
    for ei,v in res.items():
        if v: a,b=ff[ei]; full_on.add(frozenset((a,b)))
    for i in free:
        dset=set()
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None: continue
            if frozenset((i,j)) in full_on: dset.add(d)
        grid[pos[i][0]][pos[i][1]]=PAIR[frozenset(dset)]
    return grid

for name,f,exp in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt',662985),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt',2663193)]:
    res,nodes=solve(open(f).read(),time_limit=120)
    g=finish(open(f).read(),res)
    print(name,'time',total_time(g),'expected',exp,'OK' if total_time(g)==exp else 'FAIL')
