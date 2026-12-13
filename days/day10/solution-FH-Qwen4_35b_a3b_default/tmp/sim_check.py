import sys
sys.path.insert(0, 'days/day10/solution-FH-Qwen4_35b_a3b_default')
import solution as s

grid, robots, shelters = s.parse_regions(s.INPUT.read_text())[1]
walk = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c in '.S@'}
D = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}

def replay(instr):
    state = sorted(robots)
    for c in instr:
        dx, dy = D[c]
        state = sorted((x+dx, y+dy) if (x+dx, y+dy) in walk else (x, y) for x, y in state)
    return state

# Example region 2 from part1: robots at row1, shelters row5
ex = open('days/day10/part1.md').read().split('```text')[1].split('```')[0]
regs = s.parse_regions(ex)
g2, r2, sh2 = regs[1]
walk2 = {(x, y) for y, row in enumerate(g2) for x, c in enumerate(row) if c in '.S@'}
def replay2(instr):
    state = sorted(r2)
    for c in instr:
        dx, dy = D[c]
        state = sorted((x+dx, y+dy) if (x+dx, y+dy) in walk2 else (x, y) for x, y in state)
    return state
print('example 2 replay DDRRRRDDLLDRDRRR:')
fin = replay2('DDRRRRDDLLDRDRRR')
print(' final:', fin)
print(' shelters:', sorted(sh2))
print(' all on shelters:', set(fin) == set(sh2))
