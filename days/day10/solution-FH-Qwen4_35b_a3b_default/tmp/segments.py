import sys
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

regions = s.parse_regions(s.INPUT.read_text())
for idx in (1,):
    grid, robots, shelters = regions[idx]
    height, width = len(grid), len(grid[0])
    walk = [[grid[y][x] in '.S@' for x in range(width)] for y in range(height)]
    robots = sorted(robots)
    # find vertical corridors: columns where every row 1..height-2 is walkable
    print('region', idx + 1, 'height', height, 'width', width)
    col_open = []
    for x in range(width):
        col_open.append(all(walk[y][x] for y in range(height)))
    # segments between fully wall columns
    walls = [x for x in range(width) if not col_open[x]]
    print('wall columns:', walls)
