"""Day 10 Part Two: broadcast mode.

Every instruction moves all robots in the region. The state is the set of robot
positions (robots are interchangeable for the goal, so a frozenset is enough).
BFS over these sets finds the fewest instructions that put every robot on a
shelter at the same time.
"""

import sys
from collections import deque
from pathlib import Path

from solution import EXAMPLE, parse_regions

DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def passable(grid, r, c):
    return 0 <= r < len(grid) and 0 <= c < len(grid[r]) and grid[r][c] in ".S@"


def broadcast_cost(grid, rule="pre"):
    robots, shelters = [], set()
    for r, line in enumerate(grid):
        for c, ch in enumerate(line):
            if ch == "@":
                robots.append((r, c))
            elif ch == "S":
                shelters.add((r, c))
    start = frozenset(robots)
    goal = frozenset(shelters)
    if start == goal:
        return 0
    seen = {start}
    queue = deque([(start, 0)])
    while queue:
        state, dist = queue.popleft()
        for dr, dc in DIRS:
            new = set()
            if rule == "pre":
                # target must be free before the instruction is applied
                for r, c in state:
                    nr, nc = r + dr, c + dc
                    if passable(grid, nr, nc) and (nr, nc) not in state:
                        new.add((nr, nc))
                    else:
                        new.add((r, c))
            else:
                # sequential: robots moving into a cell freed this step are allowed
                occupied = set(state)
                order = sorted(state, key=lambda p: -(p[0] * dr + p[1] * dc))
                for r, c in order:
                    nr, nc = r + dr, c + dc
                    if passable(grid, nr, nc) and (nr, nc) not in occupied:
                        occupied.discard((r, c))
                        occupied.add((nr, nc))
                        new.add((nr, nc))
                    else:
                        new.add((r, c))
            if len(new) != len(state):
                continue
            nxt = frozenset(new)
            if nxt == goal:
                return dist + 1
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, dist + 1))
    raise ValueError("no solution")


def solve(text, rule="pre"):
    costs = [broadcast_cost(g, rule) for g in parse_regions(text)]
    product = 1
    for c in costs:
        product *= c
    return product, costs


def main():
    rule = "seq" if "--seq" in sys.argv else "pre"
    if "--example" in sys.argv:
        print("example region costs:", solve(EXAMPLE, rule)[1])
        return
    path = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
    product, costs = solve(path.read_text(), rule)
    print("region costs:", costs)
    print(product)


if __name__ == "__main__":
    main()
