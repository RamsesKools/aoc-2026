"""Advent of Code 2026 day 9: Peaceful Parlor.

Model: every grid edge between orthogonally adjacent cells is either a
connection (1) or not (0). Every non-obstruction cell has exactly two
connections; known traces fix their four edges, obstructions and the board
border force 0. A damaged trace is deduced when all four of its edges are
determined.

Two deduction engines:
  * propagate(): local rule propagation (k ones known -> rest 0, or the
    unknowns are exactly what is needed -> all 1).
  * backbone(): exact; finds the edges that have the same value in every full
    solution, via a bipartite degree-2 b-matching (max flow) and SCCs of the
    residual graph. It deduces MORE than the puzzle intends (third example
    gives 2080566 instead of 1853455), so the answer uses propagate().
"""
import sys
from pathlib import Path

sys.setrecursionlimit(10000)

DIRS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
SHAPES = {"|": "UD", "-": "LR", "F": "DR", "7": "DL", "L": "UR", "J": "UL"}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
BY_DIRS = {frozenset(v): k for k, v in SHAPES.items()}


def parse(text):
    return [list(line) for line in text.strip("\n").splitlines()]


def edge_key(r, c, d):
    dr, dc = DIRS[d]
    a, b = (r, c), (r + dr, c + dc)
    return (a, b) if a < b else (b, a)


def build(grid):
    """Return cells, cell->edges map, and initial edge values (None = unknown)."""
    h, w = len(grid), len(grid[0])
    cells = [(r, c) for r in range(h) for c in range(w) if grid[r][c] != "#"]
    inc = {}
    val = {}
    for r, c in cells:
        inc[(r, c)] = {}
        for d, (dr, dc) in DIRS.items():
            e = edge_key(r, c, d)
            inc[(r, c)][d] = e
            nr, nc = r + dr, c + dc
            if not (0 <= nr < h and 0 <= nc < w) or grid[nr][nc] == "#":
                val[e] = 0
            else:
                val.setdefault(e, None)
    for r, c in cells:
        ch = grid[r][c]
        if ch in SHAPES:
            for d, e in inc[(r, c)].items():
                v = 1 if d in SHAPES[ch] else 0
                if val[e] is not None and val[e] != v:
                    raise ValueError(f"contradiction at {(r, c)}")
                val[e] = v
    return cells, inc, val


def propagate(grid):
    cells, inc, val = build(grid)
    changed = True
    while changed:
        changed = False
        for p in cells:
            es = list(inc[p].values())
            ones = sum(1 for e in es if val[e] == 1)
            unk = [e for e in es if val[e] is None]
            if ones > 2 or ones + len(unk) < 2:
                raise ValueError(f"contradiction at {p}")
            if not unk:
                continue
            if ones == 2:
                for e in unk:
                    val[e] = 0
                changed = True
            elif ones + len(unk) == 2:
                for e in unk:
                    val[e] = 1
                changed = True
    return cells, inc, val


def backbone(grid):
    """Exact: edge value fixed iff equal in all solutions. Returns val dict."""
    cells, inc, val0 = build(grid)
    black = [p for p in cells if (p[0] + p[1]) % 2 == 0]
    white = [p for p in cells if (p[0] + p[1]) % 2 == 1]
    # Required degree after removing forced-1 edges; free edges are the unknowns.
    need = {}
    for p in cells:
        ones = sum(1 for e in inc[p].values() if val0[e] == 1)
        need[p] = 2 - ones
        if need[p] < 0:
            raise ValueError("over-connected")
    free = [e for e, v in val0.items() if v is None]
    # Flow network: S -> black (cap need), black -> white (cap 1 per free edge), white -> T.
    idx = {p: i for i, p in enumerate(cells)}
    n = len(cells) + 2
    S, T = n - 2, n - 1
    to, cap, head, nxt = [], [], [-1] * n, []

    def add(u, v, c):
        for a, b, cc in ((u, v, c), (v, u, 0)):
            to.append(b); cap.append(cc); nxt.append(head[a]); head[a] = len(to) - 1
        return len(to) - 2

    for p in black:
        if need[p]:
            add(S, idx[p], need[p])
    for p in white:
        if need[p]:
            add(idx[p], T, need[p])
    edge_arc = {}
    for e in free:
        a, b = e
        if (a[0] + a[1]) % 2 == 1:
            a, b = b, a
        edge_arc[e] = add(idx[a], idx[b], 1)

    # Dinic
    from collections import deque
    total = 0
    while True:
        level = [-1] * n
        level[S] = 0
        q = deque([S])
        while q:
            u = q.popleft()
            a = head[u]
            while a != -1:
                if cap[a] and level[to[a]] < 0:
                    level[to[a]] = level[u] + 1
                    q.append(to[a])
                a = nxt[a]
        if level[T] < 0:
            break
        it = head[:]

        def dfs(u, f):
            if u == T:
                return f
            while it[u] != -1:
                a = it[u]
                v = to[a]
                if cap[a] and level[v] == level[u] + 1:
                    d = dfs(v, min(f, cap[a]))
                    if d:
                        cap[a] -= d
                        cap[a ^ 1] += d
                        return d
                it[u] = nxt[a]
            return 0

        while True:
            f = dfs(S, 10**9)
            if not f:
                break
            total += f
    need_b = sum(need[p] for p in black)
    need_w = sum(need[p] for p in white)
    if total != need_b or need_b != need_w:
        raise ValueError(f"no full solution (flow {total}, need {need_b}/{need_w})")

    # SCC on residual graph (Tarjan, iterative).
    index = [-1] * n
    low = [0] * n
    comp = [-1] * n
    onstk = [False] * n
    stk = []
    counter = 0
    ncomp = 0
    for s in range(n):
        if index[s] != -1:
            continue
        work = [(s, head[s])]
        index[s] = low[s] = counter; counter += 1
        stk.append(s); onstk[s] = True
        while work:
            u, a = work[-1]
            if a != -1:
                work[-1] = (u, nxt[a])
                if cap[a]:
                    v = to[a]
                    if index[v] == -1:
                        index[v] = low[v] = counter; counter += 1
                        stk.append(v); onstk[v] = True
                        work.append((v, head[v]))
                    elif onstk[v]:
                        low[u] = min(low[u], index[v])
            else:
                work.pop()
                if work:
                    pu = work[-1][0]
                    low[pu] = min(low[pu], low[u])
                if low[u] == index[u]:
                    while True:
                        v = stk.pop(); onstk[v] = False; comp[v] = ncomp
                        if v == u:
                            break
                    ncomp += 1

    val = dict(val0)
    for e, a in edge_arc.items():
        u, v = to[a ^ 1], to[a]
        if comp[u] != comp[v]:
            val[e] = 1 if cap[a] == 0 else 0
    return cells, inc, val


def render_and_cost(grid, cells, inc, val):
    out = [row[:] for row in grid]
    total = 0
    for r, c in cells:
        es = inc[(r, c)]
        if any(val[e] is None for e in es.values()):
            continue
        dirs = frozenset(d for d, e in es.items() if val[e] == 1)
        ch = BY_DIRS[dirs]
        out[r][c] = ch
        total += COST[ch] * (1 + r + 1000 * c)
    return total, "\n".join("".join(row) for row in out)


def solve(text, engine=backbone):
    grid = parse(text)
    return render_and_cost(grid, *engine(grid))


EXAMPLES = [
    ("""...#..
......
F...F.
L..7..
......
...#..""", 290521, """F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ"""),
    ("""F-7
|#|
L-J""", 50104, None),
    ("""..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""", 1853455, """F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J"""),
]


PART2_EXAMPLES = [(EXAMPLES[0][0], 662985), (EXAMPLES[2][0], 2663193)]


def main():
    for engine in (propagate,):
        for text, want, board in EXAMPLES:
            got, rendered = solve(text, engine)
            ok = got == want and (board is None or rendered == board)
            print(f"{engine.__name__} example: {got} (want {want}) {'OK' if ok else 'FAIL'}")
            if not ok:
                print(rendered)
    path = Path(__file__).resolve().parents[3] / "inputs" / "day09" / "puzzle_input.txt"
    text = path.read_text()
    got, _ = solve(text, propagate)
    print(f"Part 1: {got}")

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import part2
    for text2, want in PART2_EXAMPLES:
        sols, _, _ = part2.solve(text2)
        got2 = [t for t, _ in sols]
        print(f"part2 example: {got2} (want [{want}]) {'OK' if got2 == [want] else 'FAIL'}")
    sols, _, _ = part2.solve(text)
    if len(sols) != 1:
        print(f"Part 2: expected one solution, found {len(sols)}")
    total2, board = sols[0]
    check_loop(text, board)
    print(f"Part 2: {total2}")


def check_loop(original, board):
    """Independent check: board keeps known traces, is one closed loop over all non-# tiles."""
    og = parse(original)
    bg = parse(board)
    h, w = len(bg), len(bg[0])
    tiles = [(r, c) for r in range(h) for c in range(w) if bg[r][c] != "#"]
    for r, c in tiles:
        assert og[r][c] in (".", bg[r][c]), (r, c)
        for d in SHAPES[bg[r][c]]:
            dr, dc = DIRS[d]
            nr, nc = r + dr, c + dc
            assert 0 <= nr < h and 0 <= nc < w, (r, c)
            back = {"U": "D", "D": "U", "L": "R", "R": "L"}[d]
            assert bg[nr][nc] in SHAPES and back in SHAPES[bg[nr][nc]], (r, c)
    start = tiles[0]
    prev, cur, steps = None, start, 0
    while True:
        r, c = cur
        nxts = [(r + DIRS[d][0], c + DIRS[d][1]) for d in SHAPES[bg[r][c]]]
        nxt_ = nxts[0] if nxts[0] != prev else nxts[1]
        prev, cur = cur, nxt_
        steps += 1
        if cur == start:
            break
    assert steps == len(tiles), (steps, len(tiles))


if __name__ == "__main__":
    main()
