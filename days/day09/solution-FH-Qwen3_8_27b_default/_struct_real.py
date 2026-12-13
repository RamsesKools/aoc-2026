import sys, collections, time
sys.setrecursionlimit(1000000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
exec(src.split("if __name__")[0])
data=open('inputs/day09/puzzle_input.txt').read()
raw=data.splitlines(); cols=max(len(l) for l in raw); grid=[list(l.ljust(cols)) for l in raw]; part1_deduce(grid); rows=len(grid)
vid=[[None]*cols for _ in range(rows)]; pos=[]
for r in range(rows):
    for c in range(cols):
        if grid[r][c]!='#': vid[r][c]=len(pos); pos.append([r,c,grid[r][c]])
N=len(pos); ports=[[None]*4 for _ in range(N)]
for i,(r,c,sh) in enumerate(pos):
    for di,d in enumerate(DIRS):
        dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
        if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]!='#': ports[i][di]=vid[nr][nc]
free_set=set(i for i in range(N) if pos[i][2]=='.'); free=[i for i in range(N) if i in free_set]
need_local={}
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
print('total comps',len(comps),'free',len(free))
from collections import Counter
nonunique=[]
for comp in comps:
    mset=set(comp); loc=[(a,b) for (a,b) in ff if a in mset and b in mset]; cn={v:need[v] for v in mset}
    sols=bmatch(cn,loc,cap=3)
    if len(sols)>1: nonunique.append((comp,loc,cn,sols))
print('non-unique components:',len(nonunique))
print('sizes of non-unique:',sorted(len(c[0]) for c in nonunique))
print('matching counts (capped3):',Counter(len(c[3]) for c in nonunique))
