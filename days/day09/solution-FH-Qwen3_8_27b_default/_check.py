exec(open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read().split("if __name__")[0])
data = open('inputs/day09/puzzle_input.txt').read()
grid, rows, cols = solve_part1(data)
NEIGHBOR = {'up':(-1,0,'down'),'down':(1,0,'up'),'left':(0,-1,'right'),'right':(0,1,'left')}
# For each free cell, count how many of its 4 neighbors are free ('.')
from collections import Counter
free = [(r,c) for r in range(rows) for c in range(cols) if grid[r][c]=='.']
free_set = set(free)
# distribution of number of free neighbors
dist = Counter()
for (r,c) in free:
    fn = 0
    for d in NEIGHBOR:
        dr,dc,_=NEIGHBOR[d]
        nr,nc=r+dr,c+dc
        if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]=='.':
            fn+=1
    dist[fn]+=1
print('free-neighbor count distribution (free neighbors: #cells):', dict(sorted(dist.items())))
# how many free cells are forced by fixed neighbors
forced=0
for (r,c) in free:
    C=set();D=set()
    for d in NEIGHBOR:
        dr,dc,nd=NEIGHBOR[d]
        nr,nc=r+dr,c+dc
        if nr<0 or nr>=rows or nc<0 or nc>=cols:
            D.add(d); continue
        nt=grid[nr][nc]
        if nt=='#': D.add(d)
        elif nt=='.': continue
        else:
            if nd in CONNECTS[nt]: C.add(d)
            else: D.add(d)
    if len(C)==2 or len(D)==2: forced+=1
print('free cells forced by fixed neighbors:', forced, 'of', len(free))
# how many free cells have a free neighbor at all
print('free cells with >=1 free neighbor:', sum(v for k,v in dist.items() if k>=1))
# connected components of free cells
import collections
seen=set(); comps=[]
for f in free:
    if f in seen: continue
    stack=[f]; seen.add(f); comp=[]
    while stack:
        cur=stack.pop(); comp.append(cur)
        r,c=cur
        for d in NEIGHBOR:
            dr,dc,_=NEIGHBOR[d]
            nr,nc=r+dr,c+dc
            if (nr,nc) in free_set and (nr,nc) not in seen:
                seen.add((nr,nc)); stack.append((nr,nc))
    comps.append(comp)
print('number of free-cell connected components:', len(comps))
sizes=Counter(len(c) for c in comps)
print('component size distribution:', dict(sorted(sizes.items())))
