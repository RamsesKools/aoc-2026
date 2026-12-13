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
by_size=collections.defaultdict(list)
for root,members in comps.items(): by_size[len(members)].append(members)
# show one size-4 component with its surrounding
def show(members, label):
    print('=== component', label, 'size', len(members))
    pts=[(pos[i][0],pos[i][1]) for i in members]
    rs=sorted(set(p[0] for p in pts)); cs=sorted(set(p[1] for p in pts))
    for r in range(min(rs)-1,max(rs)+2):
        line=[]
        for c in range(min(cs)-1,max(cs)+2):
            ch=grid[r][c]
            if ch=='.':
                # is it in this component?
                line.append('o')
            else:
                line.append(ch)
        print(''.join(line))
show(by_size[4][0],'size4')
show(by_size[78][0],'size78 (first 20 rows)')
