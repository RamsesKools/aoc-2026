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
need=[2]*N
for i in free_set:
    for di in range(4):
        j=ports[i][di]
        if j is None or j in free_set: continue
        op=NEIGHBOR[DIRS[di]][2]
        if op in CONNECTS[pos[j][2]]: need[i]-=1
from collections import Counter
print('need distribution among free:', dict(sorted(Counter(need[i] for i in free_set).items())))
# free-free components
ff=[]
for i in free_set:
    for di in range(4):
        j=ports[i][di]
        if j in free_set and i<j: ff.append((i,j))
parent=list(range(N))
def find(x):
    while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
    return x
for a,b in ff:
    ra,rb=find(a),find(b)
    if ra!=rb: parent[ra]=rb
comps=collections.defaultdict(list)
for i in free_set: comps[find(i)].append(i)
# For each component: # vertices, # free-free edges, sum of need, #boundary edges to fixed (forced on)
sumneed=0
for root, members in comps.items():
    sneed=sum(need[i] for i in members)
    sumneed+=sneed
    # boundary: forced-on edges to fixed
    bnd=sum(1 for i in members for di in range(4) for j in [ports[i][di]] if j is not None and j not in free_set and NEIGHBOR[DIRS[di]][2] in CONNECTS[pos[j][2]])
print('total sum of need over all free =', sumneed, '(should equal 2*#free-free edges =', 2*len(ff), ')')
# check each component: is 2*edges consistent? number of components that are "open"
# How many free vertices total have need==2 (no forced fixed edge) vs need<2
print('free vertices with need==2:', sum(1 for i in free_set if need[i]==2))
print('free vertices with need<2:', sum(1 for i in free_set if need[i]<2))
# Are any free vertices forced-off from a fixed neighbor causing need 0?
print('free vertices with need==0:', sum(1 for i in free_set if need[i]==0))
