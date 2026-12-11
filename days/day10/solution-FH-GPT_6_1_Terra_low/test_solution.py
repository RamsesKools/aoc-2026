import random
from collections import deque
from pathlib import Path
from solution import minimum_moves, solve

text = Path('days/day10/part1.md').read_text()
example = text.split('```text\n')[1].split('```')[0].strip()
assert [minimum_moves(r) for r in example.split('\n\n')] == [28, 36, 48]
assert solve(example) == 48384

random.seed(10)
for test in range(500):
    w = h = 4
    cells = {(x, y) for y in range(h) for x in range(w) if random.random() < .75}
    if len(cells) < 4:
        continue
    robots = set(random.sample(sorted(cells), 2))
    shelters = set(random.sample(sorted(cells - robots), 2))
    start, target = frozenset(robots), frozenset(shelters)
    q, seen, answer = deque([(start, 0)]), {start}, None
    while q:
        state, d = q.popleft()
        if state == target:
            answer = d
            break
        for x, y in state:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = (x + dx, y + dy)
                if p in cells and p not in state:
                    ns = state - {(x, y)} | {p}
                    if ns not in seen:
                        seen.add(ns)
                        q.append((ns, d + 1))
    grid = '\n'.join(''.join('@' if (x, y) in robots else 'S' if (x, y) in shelters else '.' if (x, y) in cells else '#' for x in range(w)) for y in range(h))
    try:
        actual = minimum_moves(grid)
    except ValueError:
        actual = None
    assert actual == answer, (grid, actual, answer)
print('Examples and 500 random grids passed')
print('Input region costs:', [minimum_moves(r) for r in Path('inputs/day10/puzzle_input.txt').read_text().strip().split('\n\n')])

from part2 import minimum_broadcast, solve as solve_broadcast
assert [minimum_broadcast(r) for r in example.split('\n\n')] == [21, 16, 34]
assert solve_broadcast(example) == 21 * 16 * 34

# Compare against unweighted full-state BFS on randomly generated isolated mazes.
for test in range(200):
    width, height = 4, 4
    sections = []
    for _ in range(2):
        cells = {(x, y) for y in range(height) for x in range(width) if random.random() < .8}
        if len(cells) < 2:
            break
        robot, shelter = random.sample(sorted(cells), 2)
        sections.append([''.join('@' if (x, y) == robot else 'S' if (x, y) == shelter else '.' if (x, y) in cells else '#' for x in range(width)) for y in range(height)])
    if len(sections) != 2:
        continue
    grid = '\n'.join('#'.join(row) for row in zip(*sections))
    rows = grid.splitlines()
    paths = {(x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c != '#'}
    start = tuple((x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c == '@')
    shelters = {(x, y) for y, row in enumerate(rows) for x, c in enumerate(row) if c == 'S'}
    q, seen, answer = deque([(start, 0)]), {start}, None
    while q:
        state, steps = q.popleft()
        if set(state) == shelters:
            answer = steps
            break
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            new = tuple((x + dx, y + dy) if (x + dx, y + dy) in paths else (x, y) for x, y in state)
            if new not in seen:
                seen.add(new)
                q.append((new, steps + 1))
    try:
        actual = minimum_broadcast(grid)
    except ValueError:
        actual = None
    assert actual == answer, (grid, actual, answer)
print('Broadcast examples and 200 random grids passed')
