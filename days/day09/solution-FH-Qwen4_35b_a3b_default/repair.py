"""Repair the board into one closed loop (day 9, part two).

Every free cell carries a trace and every trace has exactly two neighbours, so
the loop is a cycle over all of them. The search walks the loop from a start
cell, keeps the given traces intact and drops a branch as soon as an unvisited
cell is cut off from the walk.
"""
import sys
import time

from solve import BASE, DIRS, OPP, PIECES, print_time

SHAPES = {frozenset(v): k for k, v in PIECES.items()}


def adjacency(rows, height, width):
    table = {}
    for r in range(height):
        for c in range(width):
            if rows[r][c] == "#":
                continue
            table[(r, c)] = [(r + DIRS[d][0], c + DIRS[d][1]) for d in DIRS
                             if 0 <= r + DIRS[d][0] < height
                             and 0 <= c + DIRS[d][1] < width
                             and rows[r + DIRS[d][0]][c + DIRS[d][1]] != "#"]
    return table


def repair(rows, node_limit=20000000, time_limit=600.0, report=False):
    """Return the repaired grid, or None when it cannot be repaired."""
    height = len(rows)
    width = len(rows[0])
    free = [(r, c) for r in range(height) for c in range(width) if rows[r][c] != "#"]
    total = len(free)
    if total % 2 or len({(r + c) % 2 for r, c in free}) != 2:
        return None
    adj = adjacency(rows, height, width)
    state = {"nodes": 0, "best": 0}
    deadline = time.time() + time_limit

    def fits(cell, prev, nxt):
        """Can the trace on this cell use both walk directions?"""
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

    def cut_off(path, visited):
        """True when an unvisited cell can no longer join the walk."""
        unvisited = [cell for cell in free if cell not in visited]
        if not unvisited:
            return False
        reach = set()
        stack = [path[-1]]
        while stack:
            cell = stack.pop()
            for nb in adj[cell]:
                if nb not in visited and nb not in reach:
                    reach.add(nb)
                    stack.append(nb)
        return len(reach) != len(unvisited)

    def dfs(path, visited):
        state["nodes"] += 1
        if state["nodes"] % 65536 == 0:
            print(f"nodes {state['nodes']} depth {len(path)}", flush=True)
        if state["nodes"] % 256 == 0 and time.time() > deadline:
            raise RuntimeError("time limit")
        if state["nodes"] > node_limit:
            raise RuntimeError("node limit")
        if len(path) > state["best"]:
            state["best"] = len(path)
        if len(path) == total:
            first, last = path[0], path[-1]
            if abs(first[0] - last[0]) + abs(first[1] - last[1]) != 1:
                return None
            if not fits(last, path[-2], first):
                return None
            return path
        head = path[-1]
        options = [nb for nb in adj[head] if nb not in visited]
        options.sort(key=lambda cell: (
            sum(1 for nb in adj[cell] if nb not in visited and nb != head), cell))
        for nxt in options:
            if state["nodes"] > node_limit:
                raise RuntimeError("node limit")
            if not fits(head, path[-2] if len(path) > 1 else None, nxt):
                continue
            visited.add(nxt)
            path.append(nxt)
            if not cut_off(path, visited) and dfs(path, visited):
                return path
            path.pop()
            visited.discard(nxt)
        return None

    try:
        path = dfs([free[0]], {free[0]})
    except RuntimeError as exc:
        if report:
            print(f"stopped at {state['nodes']} nodes, deepest {state['best']}: {exc}",
                  file=sys.stderr)
        return None
    if report:
        print(f"nodes {state['nodes']} deepest {state['best']}", file=sys.stderr)
    if path is None:
        return None
    grid = [["#" for _ in range(width)] for _ in range(height)]
    count = len(path)
    for i in range(count):
        r, c = path[i]
        prev, nxt = path[i - 1], path[(i + 1) % count]
        pair = set()
        for target in (prev, nxt):
            for d in DIRS:
                if (r + DIRS[d][0], c + DIRS[d][1]) == target:
                    pair.add(d)
        grid[r][c] = SHAPES[frozenset(pair)]
    return grid
