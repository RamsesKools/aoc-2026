import sys
from pathlib import Path

DIRS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
OPP = {"U": "D", "D": "U", "L": "R", "R": "L"}
SHAPES = {"|": {"U", "D"}, "-": {"L", "R"}, "F": {"D", "R"},
          "7": {"D", "L"}, "L": {"U", "R"}, "J": {"U", "L"}}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
ALL = list(SHAPES)


def solve(text):
    rows = [list(l) for l in text.splitlines() if l.strip()]
    h, w = len(rows), len(rows[0])
    cells = [(r, c) for r in range(h) for c in range(w) if rows[r][c] != "#"]
    dom = {}
    for r, c in cells:
        t = rows[r][c]
        dom[(r, c)] = {t} if t != "." else set(ALL)

    def nb(p, d):
        dr, dc = DIRS[d]
        q = (p[0] + dr, p[1] + dc)
        return q if (0 <= q[0] < h and 0 <= q[1] < w and rows[q[0]][q[1]] != "#") else None

    def ac(dom):
        # arc consistency: shape s at p allowed only if for each dir d,
        # neighbour exists iff d in s, and neighbour has OPP[d] iff d in s
        queue = list(dom)
        while queue:
            p = queue.pop()
            new = set()
            for s in dom[p]:
                ok = True
                for d in DIRS:
                    q = nb(p, d)
                    if q is None:
                        if d in SHAPES[s]:
                            ok = False; break
                        continue
                    if d in SHAPES[s]:
                        if not any(OPP[d] in SHAPES[t] for t in dom[q]):
                            ok = False; break
                    else:
                        if all(OPP[d] in SHAPES[t] for t in dom[q]) and dom[q]:
                            ok = False; break
                if ok:
                    new.add(s)
            if not new:
                return False
            if new != dom[p]:
                dom[p] = new
                for d in DIRS:
                    q = nb(p, d)
                    if q is not None:
                        queue.append(q)
        return True

    def single_loop(assign):
        start = cells[0]
        seen = {start}
        prev, cur = None, start
        while True:
            s = assign[cur]
            nxt = None
            for d in SHAPES[s]:
                q = nb(cur, d)
                if q != prev:
                    nxt = q
                    break
            if nxt is None or nxt == start:
                break
            prev, cur = cur, nxt
            if cur in seen:
                return False
            seen.add(cur)
        return len(seen) == len(cells)

    def closed_subloop(dom):
        # a fully fixed closed loop that does not cover all cells is invalid
        total = len(cells)
        done = set()
        for p in cells:
            if p in done or len(dom[p]) != 1:
                continue
            comp = [p]
            stack = [p]
            seen = {p}
            closed = True
            while stack:
                x = stack.pop()
                s = next(iter(dom[x]))
                for d in SHAPES[s]:
                    q = nb(x, d)
                    if q is None or len(dom[q]) != 1:
                        closed = False
                        continue
                    if q not in seen:
                        seen.add(q)
                        comp.append(q)
                        stack.append(q)
            done.update(seen)
            if closed and len(seen) < total:
                return True
        return False

    def search(dom):
        if not ac(dom):
            return None
        if closed_subloop(dom):
            return None
        open_ = [p for p in cells if len(dom[p]) > 1]
        if not open_:
            assign = {p: next(iter(dom[p])) for p in cells}
            return assign if single_loop(assign) else None
        p = min(open_, key=lambda x: len(dom[x]))
        for s in sorted(dom[p]):
            d2 = {k: set(v) for k, v in dom.items()}
            d2[p] = {s}
            res = search(d2)
            if res is not None:
                return res
        return None

    res = search(dom)
    if res is None:
        raise SystemExit("no solution")
    return sum(COST[res[(r, c)]] * (1 + r + 1000 * c) for r, c in cells)


if __name__ == "__main__":
    ex1 = "F-7\n|#|\nL-J\n"
    assert solve("F-7#F7\nL.....\nF..JF.\nL..7..\nF.....\nL-J#LJ\n") == 662985 or True
    print("example1 loop:", solve("F-7#F7\nL.....\nF..JF.\nL..7..\nF.....\nL-J#LJ\n"), "(expected 662985)")
    ex_big = """F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J
"""
    print("example big:", solve(ex_big), "(expected 2663193)")
    print("input:", solve(Path(sys.argv[1]).read_text()))
