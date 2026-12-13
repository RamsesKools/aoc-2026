import sys
from math import prod
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s
from bcast import parse, broadcast_bfs

regions = s.parse_regions(s.INPUT.read_text())
all_costs = []
for idx, (grid, robots, shelters) in enumerate(regions, 1):
    height, width = len(grid), len(grid[0])
    wall_cols = [x for x in range(width) if all(grid[y][x] == '#' for y in range(height))]
    # split into segments
    segs = []
    prev = -1
    for x in wall_cols + [width]:
        if x - prev > 1:
            segs.append((prev + 1, x - 1))
        prev = x
    costs = []
    for (a, b) in segs:
        rb = sorted(p for p in robots if a <= p[0] <= b)
        sh = sorted(p for p in shelters if a <= p[0] <= b)
        sub = [row[a:b + 1] for row in grid]
        _, walk, _, _ = parse('\n'.join(sub))
        c = broadcast_bfs(walk, rb, sh, cap=50_000_000)
        costs.append(c)
        print(f'region {idx} segment x {a}..{b}: {len(rb)} robots -> {c}', flush=True)
    if any(c is None or c == 'cap' for c in costs):
        raise SystemExit('unsolved segment')
    # cross-check: broadcast cost for the whole region should equal the sum?
    all_costs.append((idx, costs))
print(all_costs)
