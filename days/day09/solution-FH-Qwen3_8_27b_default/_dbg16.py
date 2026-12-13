import sys, collections, time
sys.setrecursionlimit(1000000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)

def build(data):
    raw=data.splitlines(); cols=max(len(l) for l in raw)
    grid=[list(l.ljust(cols)) for l in raw]
    part1_deduce(grid); rows=len(grid)
    vid=[[None]*cols for _ in range(rows)]; pos=[]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c]!='#': vid[r][c]=len(pos); pos.append([r,c,grid[r][c]])
    N=len(pos)
    ports=[[None]*4 for _ in range(N)]
    for i,(r,c,sh) in enumerate(pos):
        for di,d in enumerate(DIRS):
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]!='#': ports[i][di]=vid[nr][nc]
    free_set=set(i for i in range(N) if pos[i][2]=='.'); free=[i for i in free_set]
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
    forced=[]
    for i in range(N):
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or i>j: continue
            if i in free_set and j in free_set: continue
            op=NEIGHBOR[d][2]
            on=False
            if i in free_set: on= op in CONNECTS[pos[j][2]]
            elif j in free_set: on= op in CONNECTS[pos[i][2]]
            else: on= op in CONNECTS[pos[i][2]] and op in CONNECTS[pos[j][2]]
            if on: forced.append((i,j))
    return grid,rows,cols,vid,pos,N,ports,free_set,free,need,ff,forced

data=open('days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt').read()
grid,rows,cols,vid,pos,N,ports,free_set,free,need,ff,forced=build(data)
print('N',N,'forced',len(forced),'ff',len(ff),'total_ff_needed',N-len(forced))
# Check forced is forest
parent=list(range(N))
def find(x):
    while parent[x]!=x: parent[x]=parent[parent[x]];x=parent[x]
    return x
forced_cycle=False
for a,b in forced:
    ra,rb=find(a),find(b)
    if ra==rb: forced_cycle=True
    else: parent[ra]=rb
print('forced has cycle:',forced_cycle)
# known solution single cycle check
sol=["F-7#F7","L7|FJ|","FJLJFJ","L7F7L7","FJ|L7|","L-J#LJ"]
kon=set()
for r in range(rows):
    for c in range(cols):
        sh=sol[r][c]
        if sh=='#':continue
        for d in CONNECTS[sh]:
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and sol[nr][nc]!='#':
                e=frozenset((vid[r][c],vid[nr][nc])); kon.add(e)
p2=list(range(N))
def f2(x):
    while p2[x]!=x: p2[x]=p2[p2[x]];x=p2[x]
    return x
for e in kon:
    a,b=tuple(e);ra,rb=f2(a),f2(b)
    if ra!=rb:p2[ra]=rb
roots=set(f2(i) for i in range(N))
print('known solution: roots',len(roots),'oncount',len(kon),'(N=',N,')')
