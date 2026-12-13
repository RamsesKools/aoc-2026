import sys
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

regions = s.parse_regions(s.INPUT.read_text())
for idx in (0, 1, 2, 3, 4):
    grid, robots, shelters = regions[idx]
    height, width = len(grid), len(grid[0])
    wall_cols = [x for x in range(width) if all(grid[y][x] == '#' for y in range(height))]
    wall_rows = [y for y in range(height) if all(c == '#' for c in grid[y])]
    print(f'region {idx+1}: {height}x{width}, full wall cols {len(wall_cols)}, wall rows {wall_rows}')
