import sys
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
height, width = len(grid), len(grid[0])
wall_cols = [x for x in range(width) if all(grid[y][x] == '#' for y in range(height))]
blocks = []
prev = -1
for x in wall_cols + [width]:
    if x - prev > 1:
        blocks.append((prev + 1, x - 1))
    prev = x
for (a, b) in blocks:
    rb = [p for p in robots if a <= p[0] <= b]
    sh = [p for p in shelters if a <= p[0] <= b]
    print(f'block x {a}..{b}: robot rel {(rb[0][0]-a, rb[0][1])}, shelter rel {(sh[0][0]-a, sh[0][1])}')
    for y in range(height):
        print('   ', grid[y][a:b+1])
