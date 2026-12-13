import sys
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

ex = open('days/day10/part1.md').read().split('```text')[1].split('```')[0]
grid, robots, shelters = s.parse_regions(ex)[0]
walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}
# components
seen = set()
comps = []
for p in sorted(walk):
    if p in seen:
        continue
    comp = set()
    q = deque([p])
    comp.add(p)
    while q:
        x, y = q.popleft()
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n = (x+dx, y+dy)
            if n in walk and n not in seen:
                seen.add(n); comp.add(n); q.append(n)
    comps.append(comp)
print('components:', len(comps))
for i, c in enumerate(comps):
    rb = [p for p in robots if p in c]
    sh = [p for p in shelters if p in c]
    print(f'  comp {i}: {len(c)} tiles, robots {rb}, shelters {sh}')
