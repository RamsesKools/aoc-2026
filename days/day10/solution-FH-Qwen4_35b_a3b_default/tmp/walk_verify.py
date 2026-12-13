import re
import sys
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

txt = open('days/day10/part2.md').read()
block = re.findall(r'```text\n(.*?)```', txt, re.S)[0]
sections = [sec.split('\n') for sec in re.split(r'\n\n', block.strip())]
grids = [[r for r in sec[1:] if r.strip()] for sec in sections]
g0 = grids[0]
walk = {(x, y) for y, row in enumerate(g0) for x, c in enumerate(row) if c in '.S@'}
D = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}

def robots_in(grid):
    return sorted((x, y) for y, row in enumerate(grid)
                  for x, c in enumerate(row) if c == '@')

state = robots_in(g0)
print('start', state)
ok = True
for i, c in enumerate('RRRRDLLLLDDDDRRUURRDD'):
    dx, dy = D[c]
    new = sorted((x + dx, y + dy) if (x + dx, y + dy) in walk else (x, y)
                 for x, y in state)
    exp = robots_in(grids[i + 1])
    if new != exp:
        print(f'step {i+1} {c}: sim {new} != grid {exp}')
        ok = False
    state = new
print('walkthrough reproduced exactly:', ok)
print('final:', state)
