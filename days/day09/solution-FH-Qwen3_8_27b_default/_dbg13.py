import sys, collections
sys.setrecursionlimit(100000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
data=open('days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt').read()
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
# component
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
# Known solution on-edges
sol=["F7F-7F7F-7","|||FJ||L7|","||||FJL-J|","|LJLJF---J","L--7#L---7","F--JF-7F7|","|F7#L7||||","|||F7|LJLJ","|||||L---7","LJLJL----J"]
kon=set()
for r in range(rows):
    for c in range(cols):
        sh=sol[r][c]
        if sh=='#':continue
        for d in CONNECTS[sh]:
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and sol[nr][nc]!='#':
                kon.add(frozenset((vid[r][c],vid[nr][nc])))
# For the size-23 component
for comp in comps:
    if len(comp)==23:
        mset=set(comp)
        loc=[(a,b) for (a,b) in ff if a in mset and b in mset]
        print('comp23 vertices',len(comp),'loc edges',len(loc),'sum need',sum(need[v] for v in mset))
        # known free-free on-edges within this component
        known_ff=[(a,b) for (a,b) in loc if frozenset((a,b)) in kon]
        print('known ff-on in comp:',len(known_ff),'(should = sum need/2 =',sum(need[v] for v in mset)//2,')')
        # check each vertex's known on-count
        for v in mset:
            oc=sum(1 for (a,b) in known_ff if a==v or b==v)
            if oc!=need[v]:
                print('  vertex',v,pos[v],'need',need[v],'known on-count',oc,'MISMATCH')
        # Is known_ff a valid matching per need?
        deg={v:0 for v in mset}
        for a,b in known_ff: deg[a]+=1;deg[b]+=1
        ok=all(deg[v]==need[v] for v in mset)
        print('known_ff satisfies need?',ok)
