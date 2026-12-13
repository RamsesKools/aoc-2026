"""Day 9, part two: repair every damaged trace into one closed loop.

Every free cell has to carry a trace and the traces have to form a single
closed loop, so this is a Hamiltonian cycle search over the free cells. The
solver builds candidate loops, repairs them into shapes, and scores the print
time; it keeps the cheapest valid board it can find.
"""
import random

from solve import BASE, DIRS, OPP, PIECES, print_time

CYCLE = "udlr"  # clockwise


def shapes_for(path, height, width):
    """Turn a closed walk over the free cells into a grid of trace shapes."""
    grid = [["#" if False else "#" for _ in range(width)] for _ in range(height)]
    n = len(path)
    for i in range(n):
        r, c = path[i]
        prev, nxt = path[i - 1], path[(i + 1) % n]
        pd = next(d for d in DIRS if (r + DIRS[d][0], c + DIRS[d][1]) == prev)
        nd = next(d for d in DIRS if (r + DIRS[d][0], c + DIRS[d][1]) == nxt)
        straight = CYCLE[(CYCLE.index(pd) + 1) % 4] != nd
        grid[r][c] = straight_map(pd, nd) if straight else \
            {"ur": "L", "rd": "F", "dl": "7", "lu": "J"}[pd + nd]
    return grid


def straight_map(pd, nd):
    """A straight tile through the two directions, or a corner shape."""
    pair = "".join(sorted(pd + nd))
    if pair == "dl":
        return "|"
    if pair == "lr":
        return "-"
    return {"ur": "L", "rd": "F", "dl": "7", "lu": "J"}[pd + nd]


def valid(grid, rows, height, width):
    """Check the board is a repair of rows and one closed loop."""
    traces = 0
    for r in range(height):
        for c in range(width):
            if rows[r][c] == "#":
                if grid[r][c] != "#":
                    return None
                continue
            char = grid[r][c]
            if char not in BASE:
                return None
            traces += 1
            if rows[r][c] not in (".", char):
                return None
            for d in DIRS:
                rr, cc = r + DIRS[d][0], c + DIRS[d][1]
                if d in PIECES[char]:
                    if not (0 <= rr < height and 0 <= cc < width):
                        return None
                    if grid[rr][cc] == "#" or OPP[d] not in PIECES[grid[rr][cc]]:
                        return None
                else:
                    if 0 <= rr < height and 0 <= cc < width \
                            and grid[rr][cc] in BASE \
                            and OPP[d] in PIECES[grid[rr][cc]]:
                        return None
    if traces != sum(1 for r in range(height) for c in range(width)
                     if rows[r][c] != "#"):
        return None
    start = next((r, c) for r in range(height) for c in range(width)
                 if grid[r][c] in BASE)
    seen = {start}
    frontier = [start]
    while frontier:
        r, c = frontier.pop()
        for d in PIECES[grid[r][c]]:
            rr, cc = r + DIRS[d][0], c + DIRS[d][1]
            if grid[rr][cc] in BASE and (rr, cc) not in seen:
                seen.add((rr, cc))
                frontier.append((rr, cc))
    if len(seen) != traces:
        return None
    return grid


def candidate(rows, height, width, rnd):
    """Random Hamiltonian walk over the free cells."""
    free = [(r, c) for r in range(height) for c in range(width)
            if rows[r][c] != "#"]
    if len(free) % 2:
        return None
    parity = {(r + c) % 2 for r, c in free}
    if len(parity) != 2:
        return None
    start = rnd.choice(free)
    path = [start]
    used = {start}
    cur = start
    while True:
        r, c = cur
        want = (r + c) % 2 ^ 1
        moves = []
        for d in DIRS:
            rr, cc = r + DIRS[d][0], c + DIRS[d][1]
            if not (0 <= rr < height and 0 <= cc < width):
                continue
            if rows[rr][cc] == "#" or (rr, cc) in used:
                continue
            if (rr + cc) % 2 != want:
                continue
            escapes = 0
            for d2 in DIRS:
                r2, c2 = rr + DIRS[d2][0], cc + DIRS[d2][1]
                if 0 <= r2 < height and 0 <= c2 < width and rows[r2][c2] != "#" \
                        and (r2, c2) not in used and (r2, c2) != (rr, cc):
                    escapes += 1
            moves.append((escapes, rnd.random(), (rr, cc)))
        if not moves:
            break
        moves.sort()
        cur = moves[0][2]
        used.add(cur)
        path.append(cur)
    if len(path) != len(free):
        return None
    if abs(path[0][0] - cur[0]) + abs(path[0][1] - cur[1]) != 1:
        return None
    return path


def solve(rows):
    """Cheapest valid print time over the candidate loops tried."""
    height = len(rows)
    width = len(rows[0])
    rnd = random.Random(2026)
    best = None
    for _ in range(300):
        path = candidate(rows, height, width, rnd)
        if path is None:
            continue
        grid = shapes_for(path, height, width)
        if valid(grid, rows, height, width) is None:
            continue
        total = print_time(grid)
        if best is None or total < best:
            best = total
    return best
