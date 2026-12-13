import re

txt = open('days/day10/part1.md').read()
block = txt.split('```text')[1].split('```')[0]
regions = [r for r in block.split('\n\n') if r.strip()]
g = regions[1]
rows = g.split('\n')
print('region 2 grid:')
for y, row in enumerate(rows):
    print(y, row)
robots = sorted((x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c == '@')
shelters = sorted((x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c == 'S')
print('robots', robots)
print('shelters', shelters)

# Simulate DDRRRRDDLLDRDRRR with independent moves
walk = {(x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c in '.S'}
D = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}
instr = 'DDRRRRDDLLDRDRRR'
state = robots[:]
for c in instr:
    dx, dy = D[c]
    state = sorted((x + dx, y + dy) if (x + dx, y + dy) in walk else (x, y)
                   for x, y in state)
print('after instr:', state)
print('all on shelters?', set(state) <= set(shelters), 'count', len(state))
