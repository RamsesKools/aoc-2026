exec(open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read().split("if __name__")[0])
data = open('inputs/day09/puzzle_input.txt').read()
grid, rows, cols = solve_part1(data)
print('rows', rows, 'cols', cols)
from collections import Counter
cnt = Counter()
for r in range(rows):
    for c in range(cols):
        cnt[grid[r][c]] += 1
print('cell counts:', dict(cnt))
# count free '.'
print('free dots:', cnt['.'])
# check line lengths
lens = set(len(line) for line in data.splitlines())
print('line lengths set:', sorted(lens))
