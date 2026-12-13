import sys, collections
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
data=open('inputs/day09/puzzle_input.txt').read()
raw=data.splitlines();cols=max(len(l) for l in raw);grid=[list(l.ljust(cols)) for l in raw];part1_deduce(grid);rows=len(grid)
vid=[[None]*cols for _ in range(rows)];pos=[]
for r in range(rows):
    for c in range(cols):
        if grid[r][c]!='#': vid[r][c]=len(pos);pos.append([r,c,grid[r][c]])
N=len(pos);ports=[[None]*4 for _ in range(N)]
for i,(r,c,sh) in enumerate(pos):
    for di,d in enumerate(DIRS):
        dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
        if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]!='#': ports[i][di]=vid[nr][nc]
free_set=set(i for i in range(N) if pos[i][2]=='.');free=[i for i in free_set]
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
nu=0; nu_counts=[]
for comp in comps:
    mset=set(comp)
    loc=[(a,b) for (a,b) in ff if a in mset and b in mset]
    sols=find_bmatchings(comp,need,loc,maxs=3)
    if len(sols)>1:
        nu+=1; nu_counts.append((len(comp),len(sols)))
print('non-unique components:',nu,'of',len(comps))
print('sizes/counts of non-unique:',sorted(nu_counts))
# Check forced backbone is a forest
forced=set()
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
        if on: forced.add(frozenset((i,j)))
print('forced on-edges:',len(forced))
parent=list(range(N))
def find(x):
    while parent[x]!=x: parent[x]=parent[parent[x]];x=parent[x]
    return x
cycles=0
for e in forced:
    a,b=sorted(e); ra,rb=find(a),find(b)
    if ra==rb: cycles+=1
    else: parent[ra]=rb
print('forced backbone cycles (0=forest):',cycles)
