import sys, collections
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
ff=set()
for i in free_set:
    for di in range(4):
        j=ports[i][di]
        if j in free_set: ff.add(frozenset((i,j)))
parent=list(range(N))
def find(x):
    while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
    return x
for a,b in ff:
    ra,rb=find(a),find(b)
    if ra!=rb: parent[ra]=rb
comps=collections.defaultdict(list)
for i in free_set: comps[find(i)].append(i)
# boundary attachments: each edge from a free vertex to a fixed vertex that is forced ON
# count per component: number of boundary attachment EDGES
from collections import Counter
attach_dist=Counter()
for root, members in comps.items():
    bnd=set()
    for i in members:
        for di in range(4):
            j=ports[i][di]
            if j is not None and j not in free_set:
                op=NEIGHBOR[DIRS[di]][2]
                if op in CONNECTS[pos[j][2]]:
                    bnd.add((i,j))
    attach_dist[len(bnd)]+=1
print('distribution of #boundary-attachment-edges per component:', dict(sorted(attach_dist.items())))
# Also: do components share fixed attachment cells?
attach_fixed=collections.defaultdict(list)
for root, members in comps.items():
    for i in members:
        for di in range(4):
            j=ports[i][di]
            if j is not None and j not in free_set:
                op=NEIGHBOR[DIRS[di]][2]
                if op in CONNECTS[pos[j][2]]:
                    attach_fixed[j].append(root)
shared=Counter(len(v) for v in attach_fixed.values())
print('fixed cells shared by #components:', dict(sorted(shared.items())))
