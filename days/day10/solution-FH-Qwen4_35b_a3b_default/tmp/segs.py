import sys
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

regions = s.parse_regions(s.INPUT.read_text())
for idx in range(5):
    grid, robots, shelters = regions[idx]
    height, width = len(grid), len(grid[0])
    wall_cols = [x for x in range(width) if all(grid[y][x] == '#' for y in range(height))]
    segs = []
    prev = -1
    for x in wall_cols + [width]:
        if x - prev > 1:
            segs.append((prev + 1, x - 1))
        prev = x
    print(f'region {idx+1}: wall cols {wall_cols}')
    for (a, b) in segs:
        rb = [p for p in robots if a <= p[0] <= b]
        sh = [p for p in shelters if a <= p[0] <= b]
        print(f'   segment x {a}..{b}: {len(rb)} robots, {len(sh)} shelters')
