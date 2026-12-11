import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from solution import parse, bfs, middle  # noqa: E402

DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def embed(adj, center, assign, dist):
    """Backtracking embedding of the graph as a unit grid, centre at origin."""
    order = sorted(adj, key=lambda v: dist[v])
    pos = {center: (0, 0)}
    occ = {(0, 0): center}
    for d, v in zip(DIRS, assign):
        pos[v] = d
        occ[d] = v
    fixed = set(pos)
    todo = [v for v in order if v not in fixed]

    def ok(v, c):
        if c in occ:
            return False
        if abs(c[0]) + abs(c[1]) != dist[v]:
            return False
        for w in adj[v]:
            if w in pos:
                p = pos[w]
                if abs(p[0] - c[0]) + abs(p[1] - c[1]) != 1:
                    return False
        for dx, dy in DIRS:
            n = (c[0] + dx, c[1] + dy)
            if n in occ and occ[n] not in adj[v]:
                return False
        return True

    def cands(v):
        out = []
        for w in adj[v]:
            if w in pos:
                px, py = pos[w]
                for dx, dy in DIRS:
                    c = (px + dx, py + dy)
                    if ok(v, c) and c not in out:
                        out.append(c)
                break
        return out

    # iterative DFS over todo list
    stack = []  # (index, candidate list, next candidate index)
    i = 0
    limit = 0
    while i < len(todo):
        v = todo[i]
        if len(stack) <= i:
            stack.append([cands(v), 0])
        entry = stack[i]
        placed = False
        while entry[1] < len(entry[0]):
            c = entry[0][entry[1]]
            entry[1] += 1
            if ok(v, c):
                pos[v] = c
                occ[c] = v
                placed = True
                break
        if placed:
            i += 1
            limit += 1
            if limit > 50_000_000:
                return None
        else:
            # backtrack
            stack.pop()
            i -= 1
            if i < 0:
                return None
            u = todo[i]
            c = pos.pop(u)
            del occ[c]
    return pos


def main():
    path = Path(__file__).resolve().parents[3] / "inputs/day06/puzzle_input.txt"
    adj = parse(path.read_text())
    center, n, side = middle(adj)
    dist = bfs(adj, center)
    pos = None
    for assign in itertools.permutations(sorted(adj[center])):
        pos = embed(adj, center, assign, dist)
        if pos is not None:
            break
    assert pos is not None, "no embedding found"
    # sanity: every edge is a unit step, and all cells distinct
    for u in adj:
        for w in adj[u]:
            (a, b), (c, d) = pos[u], pos[w]
            assert abs(a - c) + abs(b - d) == 1
    assert len(set(pos.values())) == len(adj)
    target = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
    for sx, sy, swap in itertools.product((1, -1), (1, -1), (False, True)):
        def T(p, sx=sx, sy=sy, swap=swap):
            x, y = (p[1], p[0]) if swap else p
            return (sx * x, sy * y)
        t = (target[1][0] - T(pos[1])[0], target[1][1] - T(pos[1])[1])
        if all((T(pos[k])[0] + t[0], T(pos[k])[1] + t[1]) == target[k] for k in (2, 3)):
            a = T(pos[2026])
            print(f"center={center} answer={a[0] + t[0]},{a[1] + t[1]}")
            return
    raise RuntimeError("no orientation matches the given coordinates")


if __name__ == "__main__":
    main()
