import re

txt = open('days/day10/part2.md').read()
block = re.findall(r'```text\n(.*?)```', txt, re.S)[0]
sections = [sec.split('\n') for sec in re.split(r'\n\n', block.strip())]
grids = [[r for r in sec[1:] if r.strip()] for sec in sections]
g = grids[0]
print('grid row1:', repr(g[1]))
print('char at (13,1):', repr(g[1][13]))
print('char at (17,2):', repr(g[2][17]))
# Is (13,1) reachable by any robot ever in walkthrough?
for i, gr in enumerate(grids):
    for y, row in enumerate(gr):
        for x, c in enumerate(row):
            if c == '@' and x == 13 and y == 1:
                print('robot at (13,1) in section', i)
