import sys
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s
from collections import deque

grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}

def bfs_from(src):
    dist = {src: 0}
    q = deque([src])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n = (x+dx, y+dy)
            if n in walk and n not in dist:
                dist[n] = dist[(x,y)] + 1
                q.append(n)
    return dist

dists = {r: bfs_from(r) for r in robots}
pts = sorted(robots)
print('pairwise distances:')
for i, a in enumerate(pts):
    for b in pts[i+1:]:
        d = dists[a].get(b)
        if d is not None:
            print(f'  {a} -> {b}: {d}')
# Can two robots ever occupy the same tile? They start distinct.
# In broadcast mode, all robots move together. Two robots collide iff at some
# point they occupy the same tile. Since they move in lockstep with the same
# instruction, relative positions change only when one is blocked by a wall.
# Check: are all robots pairwise connected in one component?
comp = set()
q = deque([pts[0]])
comp.add(pts[0])
while q:
    p = q.popleft()
    for n in ((p[0]+1,p[1]),(p[0]-1,p[1]),(p[0],p[1]+1),(p[0],p[1]-1)):
        if n in walk and n not in comp:
            comp.add(n); q.append(n)
print('component size from robot 0:', len(comp), 'of walkable', len(walk))
print('all robots in component:', all(r in comp for r in robots))
