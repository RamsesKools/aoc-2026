import sys
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

DIRS = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}
grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}
goal = set(shelters)
start = tuple(sorted(robots))

# Can any robot move up?
for name in DIRS:
    dx, dy = DIRS[name]
    ns = tuple(sorted((x + dx, y + dy) if (x + dx, y + dy) in walk else (x, y)
                      for x, y in start))
    print(name, '->', ns == start and 'no change' or 'changed')

# What tiles are on rows 2-4?
for y in range(len(grid)):
    print(y, ''.join(c for c in grid[y]))
