import sys
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
height, width = len(grid), len(grid[0])
print('grid:')
for y, row in enumerate(grid):
    print(f'{y:2d} {row}')
print()
print('robots', robots)
print('shelters', shelters)
# For each robot, which segment it lives in and where its shelter is
wall_cols = sorted({x for x in range(width) if all(grid[y][x] == '#' for y in range(height))})
print('wall cols:', wall_cols)
