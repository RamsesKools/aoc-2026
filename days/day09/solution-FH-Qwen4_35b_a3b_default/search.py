"""Search for the closed loop over every free cell (day 9, part two).

The traces have to form one loop through every free cell, so this is a
Hamiltonian cycle search. The walk tries the tightest neighbour first and
drops a branch when a free cell is left unreachable.
"""
import sys
import time

from solve import DIRS


def adjacency(rows, height, width):
    """Free neighbours of each free cell."""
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


def search(rows, node_limit=4000000, time_limit=300.0, report=False):
    """Return a closed walk over every free cell, or None."""
    height = len(rows)
    width = len(rows[0])
    free = [(r, c) for r in range(height) for c in range(width) if rows[r][c] != "#"]
    if len(free) % 2:
        return None
    if len({(r + c) % 2 for r, c in free}) != 2:
        return None
    total = len(free)
    adj = adjacency(rows, height, width)
    start = min(free)
    state = {"nodes": 0, "best": 0, "cut": 0, "dead": 0}
    deadline = time.time() + time_limit

    path = [start]
    visited = {start}

    def prune():
        """True when the branch is still worth following."""
        # the walk continues through unvisited cells only, so they must all
        # still be reachable from the head, and none may be stranded
        unvisited = [cell for cell in free if cell not in visited]
        for cell in unvisited:
            if all(nxt in visited for nxt in adj[cell]) and cell != path[-1]:
                state["dead"] += 1
                return False
        reach = set(unvisited)
        stack = [path[-1]]
        while stack:
            cell = stack.pop()
            for nxt in adj[cell]:
                if nxt not in visited and nxt not in reach:
                    reach.add(nxt)
                    stack.append(nxt)
        if len(reach) != len(unvisited):
            state["cut"] += 1
            return False
        return True

    def dfs():
        state["nodes"] += 1
        if state["nodes"] % 256 == 0 and time.time() > deadline:
            raise RuntimeError("time limit")
        if state["nodes"] > node_limit:
            raise RuntimeError("node limit")
        if len(path) > state["best"]:
            state["best"] = len(path)
        if len(path) == total:
            first, last = path[0], path[-1]
            return abs(first[0] - last[0]) + abs(first[1] - last[1]) == 1
        head = path[-1]
        options = [nxt for nxt in adj[head] if nxt not in visited]
        options.sort(key=lambda cell: (
            sum(1 for n in adj[cell] if n not in visited and n != head), cell))
        for nxt in options:
            if state["nodes"] > node_limit:
                raise RuntimeError("node limit")
            visited.add(nxt)
            path.append(nxt)
            if prune() and dfs():
                return True
            path.pop()
            visited.discard(nxt)
        return False

    try:
        found = dfs()
    except RuntimeError as exc:
        if report:
            print(f"stopped at {state['nodes']} nodes, deepest {state['best']}, "
                  f"cut {state['cut']}, dead {state['dead']}: {exc}", file=sys.stderr)
        return None
    if report:
        print(f"nodes {state['nodes']} cut {state['cut']} dead {state['dead']} "
              f"deepest {state['best']}", file=sys.stderr)
    return list(path) if found else None
