import sys, collections
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])
data=open('days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt').read()
grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(data)
# Compute forced on-edges (fixed-fixed and fixed-free) the clean way
forced=set()
for i in range(N):
    for di in range(4):
        j=ports[i][di]
        if j is None or i>j: continue
        on=False
        if i in free_set and j in free_set:
            continue
        if i in free_set:
            on= NEIGHBOR[DIRS[di]][2] in CONNECTS[pos[j][2]]
        elif j in free_set:
            on= NEIGHBOR[DIRS[di]][2] in CONNECTS[pos[i][2]]
        else:
            on= (NEIGHBOR[DIRS[di]][2] in CONNECTS[pos[i][2]]) and (NEIGHBOR[DIRS[di]][2] in CONNECTS[pos[j][2]])
        if on: forced.add(frozenset((i,j)))
print('forced on-edges (fixed-fixed+fixed-free):', len(forced))
# Count on-edges in known solution
sol="""F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ"""
# map positions to vids from the ORIGINAL grid (not solution)
# Build vid from part1 grid
vmap={}
for r in range(rows):
    for c in range(cols):
        if grid[r][c]!='#':
            vmap[(r,c)]=vid[r][c]
on_sol=set()
for r in range(rows):
    for c in range(cols):
        sh=sol[r][c]
        if sh=='#': continue
        for d in CONNECTS[sh]:
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and sol[nr][nc]!='#':
                on_sol.add(frozenset((vmap[(r,c)],vmap[(nr,nc)])))
print('total on-edges in solution:', len(on_sol), '(should be N=',N,')')
ff_on = on_sol - forced
print('free-free on-edges in solution:', len(ff_on))
print('sum(need)=', sum(need[i] for i in free), 'should = 2*free-free-on =', 2*len(ff_on))
