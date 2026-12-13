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
# degree in full trace graph (all neighbors that are trace, degree available)
avail=[0]*N
for i in range(N):
    for di in range(4):
        if ports[i][di] is not None: avail[i]+=1
from collections import Counter
degdist=Counter(avail[i] for i in free_set)
print('free vertex available-degree distribution:', dict(sorted(degdist.items())))
# free-free components
fvedges=collections.defaultdict(list); ff=[]
for i in free_set:
    for di in range(4):
        j=ports[i][di]
        if j in free_set and i<j:
            ff.append((i,j))
# component
parent=list(range(N))
def find(x):
    while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
    return x
for a,b in ff:
    ra,rb=find(a),find(b)
    if ra!=rb: parent[ra]=rb
comp=collections.defaultdict(list)
for i in free_set: comp[find(i)].append(i)
sizes=Counter(len(v) for v in comp.values())
print('num free-free components:', len(comp))
print('component size distribution:', dict(sorted(sizes.items())))
# For each component, how many of its boundary edges go to fixed cells (forcing)
