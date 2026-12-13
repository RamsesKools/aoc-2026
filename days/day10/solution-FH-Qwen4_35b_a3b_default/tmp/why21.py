import sys
from collections import deque
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

ex = open('days/day10/part1.md').read().split('```text')[1].split('```')[0]
grid, robots, shelters = s.parse_regions(ex)[0]
walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}
D = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}

# The optimal sequence from trace21: RRRRDLLLLDDDDRRUURRDD
seq = 'RRRRDLLLLDDDDRRUURRDD'
state = tuple(sorted(robots))
# Track each robot's position over time
hist = [state]
for c in seq:
    dx, dy = D[c]
    state = tuple(sorted((x + dx, y + dy) if (x + dx, y + dy) in walk else (x, y)
                         for x, y in state))
    hist.append(state)

# Which robot ends where?
print('initial:', hist[0])
print('final:  ', hist[-1])
print('shelters:', sorted(shelters))

# The key: robots start in separate components. But a robot can move into
# another component? Let's check if any robot visits tiles outside its start component.
def component_of(p):
    seen = {p}
    q = deque([p])
    while q:
        x, y = q.popleft()
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n = (x+dx, y+dy)
            if n in walk and n not in seen:
                seen.add(n); q.append(n)
    return frozenset(seen)

comps = [component_of(p) for p in sorted(robots)]
print('robot components:')
for i, (r, c) in enumerate(zip(sorted(robots), comps)):
    print(f'  robot {r}: component size {len(c)}')

# Do any robots cross between components during the optimal solution?
for t, st in enumerate(hist):
    for r in st:
        # which component does r belong to?
        for ci, c in enumerate(comps):
            if r in c:
                pass
# Instead: check if the set of tiles visited by each robot stays in its component
# Actually robots are indistinguishable in the state. Let's just check:
# does the union of all visited tiles span more than the 3 components?
all_tiles = set()
for st in hist:
    all_tiles.update(st)
print('all visited tiles:', sorted(all_tiles))
