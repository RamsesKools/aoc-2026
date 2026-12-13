import sys, collections
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])
data=open('days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt').read()
raw=data.splitlines();cols=max(len(l) for l in raw);grid=[list(l.ljust(cols)) for l in raw];part1_deduce(grid);rows=len(grid)
sol=["F-7#F7","L7|FJ|","FJLJFJ","L7F7L7","FJ|L7|","L-J#LJ"]
print('rows',rows,'cols',cols,'non# count',sum(1 for r in range(rows) for c in range(cols) if grid[r][c]!='#'))
# per-vertex degree in solution
deg=[0]*rows*cols
on_edges=0
for r in range(rows):
    for c in range(cols):
        sh=sol[r][c]
        if sh=='#': continue
        for d in CONNECTS[sh]:
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and sol[nr][nc]!='#':
                on_edges+=1
                deg[r*cols+c]+=1
print('on_edges counted (with double count per endpoint):',on_edges,'=> edges=',on_edges//2)
bad=[(r,c) for r in range(rows) for c in range(cols) if grid[r][c]!='#' and deg[r*cols+c]!=2]
print('vertices with degree!=2:',bad)
# count forced on-edges
forced=0
for i in range(rows*cols):
    r=i//cols;c=i%cols
    sh=grid[r][c]
    if sh=='#':continue
    for di,d in enumerate(DIRS):
        dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
        if nr<0 or nr>=rows or nc<0 or nc>=cols: continue
        jsh=grid[nr][nc]
        if jsh=='#' or r*cols+c>nr*cols+nc: continue
        # is this edge on in solution?
        on = (d in CONNECTS[sol[r][c]])
        if on:
            # is it forced (at least one endpoint fixed)?
            fixed = (grid[r][c]!='.') or (grid[nr][nc]!='.')
            if fixed: forced+=1
print('forced on-edges (fixed endpoints):',forced)
