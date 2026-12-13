import sys
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}
# adjacency within row 1
r1 = sorted(p for p in walk if p[1] == 1)
print('row 1 open tiles:', r1)
# Are any two robots adjacent (can they ever collide)?
pts = sorted(robots)
adj = [(a, b) for a, b in zip(pts, pts[1:]) if abs(a[0]-b[0]) == 1 and a[1] == b[1]]
print('adjacent robot pairs:', adj)
# shortest path distances between robots
from collections import deque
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
d0 = bfs_from(pts[0])
print('distances from robot 0 to others:', [(p, d0.get(p)) for p in pts[1:]])
