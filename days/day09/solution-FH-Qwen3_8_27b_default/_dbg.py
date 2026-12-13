import sys, collections
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
# Build ex1, deduce part1, then the 2x2 component
ex1="""...#..
......
F...F.
L..7..
......
...#.."""
raw=ex1.splitlines(); cols=max(len(l) for l in raw); grid=[list(l.ljust(cols)) for l in raw]; part1_deduce(grid); rows=len(grid)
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
need={i:2 for i in free_set}
for i in free_set:
    for di in range(4):
        j=ports[i][di]
        if j is None or j in free_set: continue
        op=NEIGHBOR[DIRS[di]][2]
        if op in CONNECTS[pos[j][2]]: need[i]-=1
ff=[]
for i in free_set:
    for di in range(4):
        j=ports[i][di]
        if j in free_set and i<j: ff.append((i,j))
print('need',need)
print('ff',ff)
print('free positions',[(i,pos[i]) for i in sorted(free_set)])
