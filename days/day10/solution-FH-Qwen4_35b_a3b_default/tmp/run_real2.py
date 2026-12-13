import sys, time
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s
from bcast import parse, broadcast_bfs

regions = s.parse_regions(s.INPUT.read_text())
for i in (1, 2):
    grid, robots, shelters = regions[i]
    rows, walk, rb, sh = parse('\n'.join(grid))
    t0 = time.time()
    ans = broadcast_bfs(walk, rb, sh, cap=50_000_000)
    print(f'region {i+1}: {len(rb)} robots -> {ans} in {time.time()-t0:.1f}s', flush=True)
