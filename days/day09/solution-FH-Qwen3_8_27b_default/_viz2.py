import sys, collections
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
# show first 3 size-4 and first size-78
shown=0
for comp in comps:
    if len(comp)==4 and shown<3:
        pts=[(pos[i][0],pos[i][1]) for i in comp]
        rs=sorted(set(p[0] for p in pts));cs=sorted(set(p[1] for p in pts))
        print('=== size-4 comp ===')
        for r in range(min(rs)-1,max(rs)+2):
            line=[]
            for c in range(min(cs)-1,max(cs)+2):
                if vid[r][c] in free_set: line.append('o')
                else: line.append(grid[r][c])
            print(''.join(line))
        shown+=1
# largest
for comp in comps:
    if len(comp)==78:
        pts=[(pos[i][0],pos[i][1]) for i in comp]
        rs=sorted(set(p[0] for p in pts));cs=sorted(set(p[1] for p in pts))
        print('=== size-78 comp ===')
        for r in range(min(rs),max(rs)+1):
            line=[]
            for c in range(min(cs),max(cs)+1):
                if vid[r][c] in free_set: line.append('o')
                else: line.append(grid[r][c])
            print(''.join(line))
        break
