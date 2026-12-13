import sys
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
width = len(grid[0])
height = len(grid)
wall_cols = [x for x in range(width) if all(grid[y][x] == '#' for y in range(height))]
blocks = []
prev = -1
for x in wall_cols + [width]:
    if x - prev > 1:
        blocks.append((prev + 1, x - 1))
    prev = x
product = 1
for (a, b) in blocks:
    rb = [p for p in robots if a <= p[0] <= b]
    walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row)
            if c in '.S@' and a <= x <= b}
    start = rb[0]
    seen = {start}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) in walk and (nx, ny) not in seen:
                seen.add((nx, ny))
                q.append((nx, ny))
    print(f'block x {a}..{b}: {len(rb)} robots, {len(seen)} positions')
    product *= len(seen)
print('product of positions:', product)
