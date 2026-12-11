import sys
from collections import deque
from pathlib import Path
from solution import parse_regions

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def broadcast_cost(grid, sequential=False):
    h = len(grid)
    walk = set()
    shelters = set()
    robots = []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in ".@S":
                walk.add((r, c))
            if ch == "S":
                shelters.add((r, c))
            if ch == "@":
                robots.append((r, c))
    start = tuple(sorted(robots))
    if all(p in shelters for p in start):
        return 0
    n = len(start)
    dist = {start: 0}
    q = deque([start])
    while q:
        st = q.popleft()
        for dr, dc in DIRS:
            if sequential:
                cur = list(st)
                for i in range(n):
                    r, c = cur[i]
                    nxt = (r + dr, c + dc)
                    if nxt in walk and nxt not in cur:
                        cur[i] = nxt
                ns = tuple(sorted(cur))
            else:
                occ = set(st)
                new = []
                for r, c in st:
                    nxt = (r + dr, c + dc)
                    new.append(nxt if nxt in walk and nxt not in occ else (r, c))
                ns = tuple(sorted(new))
            if ns in dist:
                continue
            dist[ns] = dist[st] + 1
            if all(p in shelters for p in ns):
                return dist[ns]
            q.append(ns)
    raise ValueError("no solution")


def solve(text, sequential=False):
    product = 1
    for g in parse_regions(text):
        product *= broadcast_cost(g, sequential)
    return product


if __name__ == "__main__":
    seq = "--seq" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--seq"]
    path = args[0] if args else "../../../inputs/day10/puzzle_input.txt"
    print(solve(Path(path).read_text(), seq))
