import sys
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
# Print block 0 (columns 0..6)
for y, row in enumerate(grid):
    print(f'{y} {row[0:7]}')
print()
# Individual shortest path for each robot to its shelter
for rb, sh in zip(robots, shelters):
    walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}
    dist = {rb: 0}
    q = deque([rb])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            nx, ny = x+dx, y+dy
            if (nx, ny) in walk and (nx, ny) not in dist:
                dist[(nx, ny)] = dist[(x, y)] + 1
                q.append((nx, ny))
    print(f'robot {rb} -> shelter {sh}: {dist.get(sh)} steps, reachable positions {len(dist)}')
