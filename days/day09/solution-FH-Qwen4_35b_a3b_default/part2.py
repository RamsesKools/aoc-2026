"""Day 9, part two: repair every trace into a single closed loop."""
import sys
import time

from solve import BASE, DIRS, OPP, PIECES, print_time

CYCLE = "udlr"


def propagate(val, height, width):
    """Fill forced shapes; None when a contradiction appears."""
    changed = True
    while changed:
        changed = False
        for r in range(height):
            for c in range(width):
                char = val[r][c]
                if char == "#":
                    continue
                if char == ".":
                    allowed = set()
                    for d in DIRS:
                        rr, cc = r + DIRS[d][0], c + DIRS[d][1]
                        if 0 <= rr < height and 0 <= cc < width and val[rr][cc] != "#":
                            allowed.add(d)
                    if len(allowed) < 2:
                        return None
                    shapes = {p for p, ds in PIECES.items() if set(ds) <= allowed}
                    if len(shapes) != 1:
                        return None
                    val[r][c] = shapes.pop()
                    changed = True
                else:
                    want = PIECES[char]
                    for d in DIRS:
                        rr, cc = r + DIRS[d][0], c + DIRS[d][1]
                        if d in want:
                            if not (0 <= rr < height and 0 <= cc < width) \
                                    or val[rr][cc] == "#":
                                return None
                        elif 0 <= rr < height and 0 <= cc < width:
                            nb = val[rr][cc]
                            if nb != "." and OPP[d] in PIECES[nb]:
                                return None
    return val


CORNERS = {("d", "r"): "F", ("d", "l"): "7", ("l", "u"): "J", ("r", "u"): "L"}


def shapes_for(path, height, width):
    """Turn a closed walk over the free cells into trace shapes."""
    grid = [["#" for _ in range(width)] for _ in range(height)]
    n = len(path)
    for i in range(n):
        r, c = path[i]
        prev, nxt = path[i - 1], path[(i + 1) % n]
        pd = next(d for d in DIRS if (r + DIRS[d][0], c + DIRS[d][1]) == prev)
        nd = next(d for d in DIRS if (r + DIRS[d][0], c + DIRS[d][1]) == nxt)
        pair = tuple(sorted((pd, nd)))
        grid[r][c] = "|" if pair == ("d", "u") else \
            "-" if pair == ("l", "r") else CORNERS[pair]
    return grid


def valid(grid, rows, height, width):
    """Check the board repairs rows and forms one closed loop."""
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
                elif 0 <= rr < height and 0 <= cc < width:
                    if grid[rr][cc] in BASE and OPP[d] in PIECES[grid[rr][cc]]:
                        return None
    if traces != sum(1 for r in range(height) for c in range(width)
                     if rows[r][c] != "#"):
        return None
    start = next((r, c) for r in range(height) for c in range(width)
                 if grid[r][c] in BASE)
    seen = {start}
    stack = [start]
    while stack:
        r, c = stack.pop()
        for d in PIECES[grid[r][c]]:
            rr, cc = r + DIRS[d][0], c + DIRS[d][1]
            if grid[rr][cc] in BASE and (rr, cc) not in seen:
                seen.add((rr, cc))
                stack.append((rr, cc))
    return grid if len(seen) == traces else None


def adjacency(rows, height, width):
    table = {}
    for r in range(height):
        for c in range(width):
            if rows[r][c] == "#":
                continue
            around = []
            for d in DIRS:
                rr, cc = r + DIRS[d][0], c + DIRS[d][1]
                if 0 <= rr < height and 0 <= cc < width and rows[rr][cc] != "#":
                    around.append((rr, cc))
            table[(r, c)] = around
    return table


def search_loop(rows, node_limit=4000000, time_limit=300.0, report=False):
    """Find a closed walk over every free cell that keeps the given traces."""
    height = len(rows)
    width = len(rows[0])
    free = [(r, c) for r in range(height) for c in range(width) if rows[r][c] != "#"]
    total = len(free)
    if total % 2:
        return None
    if len({(r + c) % 2 for r, c in free}) != 2:
        return None
    adj = adjacency(rows, height, width)
    state = {"nodes": 0, "best": 0}
    deadline = time.time() + time_limit

    def allowed(cell, prev, nxt):
        """Do both walk directions fit the trace already on the board?"""
        char = rows[cell[0]][cell[1]]
        if char not in BASE:
            return True
        pair = set()
        for target in (prev, nxt):
            if target is None:
                continue
            for d in DIRS:
                if (cell[0] + DIRS[d][0], cell[1] + DIRS[d][1]) == target:
                    pair.add(d)
        return pair <= set(PIECES[char])

    def dfs(path, visited):
        state["nodes"] += 1
        if state["nodes"] % 512 == 0 and time.time() > deadline:
            raise RuntimeError("time limit")
        if state["nodes"] > node_limit:
            raise RuntimeError("node limit")
        if len(path) > state["best"]:
            state["best"] = len(path)
        if len(path) == total:
            first, last = path[0], path[-1]
            if abs(first[0] - last[0]) + abs(first[1] - last[1]) != 1:
                return None
            if not allowed(last, path[-2], first):
                return None
            return path
        head = path[-1]
        options = [nxt for nxt in adj[head] if nxt not in visited]
        options.sort(key=lambda cell: (
            sum(1 for n in adj[cell] if n not in visited and n != head), cell))
        for nxt in options:
            if state["nodes"] > node_limit:
                raise RuntimeError("node limit")
            if not allowed(head, path[-2] if len(path) > 1 else None, nxt):
                continue
            visited.add(nxt)
            path.append(nxt)
            found = dfs(path, visited)
            if found:
                return found
            path.pop()
            visited.discard(nxt)
        return None

    try:
        return dfs([free[0]], {free[0]})
    except RuntimeError as exc:
        if report:
            print(f"stopped at {state['nodes']} nodes, deepest {state['best']}: {exc}",
                  file=sys.stderr)
        return None
