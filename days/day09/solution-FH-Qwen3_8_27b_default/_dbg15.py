import sys, collections, time
sys.setrecursionlimit(200000)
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
# For each non-unique component, count matchings (cap 5) and size, and #boundary fixed edges
from collections import Counter
size_dist=Counter(); match_dist=Counter()
nu_examples=[]
for comp in comps:
    mset=set(comp)
    loc=[(a,b) for (a,b) in ff if a in mset and b in mset]
    cn={v:need[v] for v in mset}
    sols=bmatch(cn, loc, cap=5)
    size_dist[len(comp)]+=1
    match_dist[len(sols)]+=1
    if len(sols)>1 and len(nu_examples)<3:
        nu_examples.append((comp,loc,cn,sols))
print('non-unique components:',sum(1 for k in match_dist if k>1))
print('matching-count distribution:',dict(sorted(match_dist.items())))
print('size distribution of non-unique comps:')
# print a non-unique example
if nu_examples:
    comp,loc,cn,sols=nu_examples[0]
    print('example non-unique comp size',len(comp),'matchings',len(sols))
    for s in sols:
        print('  matching',s)
