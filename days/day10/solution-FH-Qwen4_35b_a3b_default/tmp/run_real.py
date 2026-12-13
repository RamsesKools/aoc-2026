import sys
from math import prod
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s
from bcast import parse, broadcast_bfs

regions = s.parse_regions(s.INPUT.read_text())
costs = []
for i, (grid, robots, shelters) in enumerate(regions, 1):
    rows, walk, rb, sh = parse('\n'.join(grid))
    print(f'region {i}: {len(rb)} robots', flush=True)
    ans = broadcast_bfs(walk, rb, sh)
    print(f'  -> {ans}', flush=True)
    costs.append(ans)
print('product:', prod(costs))
