import re
from collections import deque

txt = open('days/day10/part2.md').read()
block = re.findall(r'```text\n(.*?)```', txt, re.S)[0]
sections = [sec.split('\n') for sec in re.split(r'\n\n', block.strip())]
grids = [[r for r in sec[1:] if r.strip()] for sec in sections]
g0 = grids[0]
walk = {(x, y) for y, row in enumerate(g0) for x, c in enumerate(row) if c in '.S'}
D = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}


def robots_in(grid):
    return sorted((x, y) for y, row in enumerate(grid)
                  for x, c in enumerate(row) if c == '@')


def sim(state, instr):
    for c in instr:
        dx, dy = D[c]
        state = sorted((x + dx, y + dy) if (x + dx, y + dy) in walk else (x, y)
                       for x, y in state)
    return state


def final_robots(grid):
    return sorted((x, y) for y, row in enumerate(grid)
                  for x, c in enumerate(row) if c in '@S')


state = robots_in(g0)
print('start', state)
allok = True
for i, c in enumerate('RRRRDLLLLDDDDRRUURRDD'):
    state = sim(state, c)
    # compare full grid content: robots shown as @, shelters as S
    shown = sorted((x, y) for x, y in state)
    # expected from walkthrough: robot chars plus any shelters they sit on?
    # The walkthrough shows '@' only where robots are; shelters stay 'S'.
    exp = robots_in(grids[i + 1])
    if shown != exp:
        print(f'step {i+1} {c}: sim {shown} vs grid {exp}')
        allok = False
print('walkthrough matches:', allok)
print('final sim robots:', state)
print('final grid robots:', robots_in(grids[21]))
