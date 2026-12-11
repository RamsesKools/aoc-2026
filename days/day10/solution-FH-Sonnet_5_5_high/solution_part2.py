import sys, heapq
from collections import deque
from pathlib import Path


def region_min(grid, log=False):
    cells = {}; pos = []; shel = []; robots = []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch != '#':
                i = len(pos); cells[(r, c)] = i; pos.append((r, c))
                if ch == '@': robots.append(i)
                if ch == 'S': shel.append(i)
    N = len(pos)
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    nxt = [[cells.get((r + dr, c + dc), -1) for (r, c) in pos] for (dr, dc) in dirs]
    keys = [[-(dr * r + dc * c) for (r, c) in pos] for (dr, dc) in dirs]
    # dmin: distance to nearest shelter (multi-source BFS)
    dmin = [None] * N
    q = deque()
    for s in shel: dmin[s] = 0; q.append(s)
    while q:
        p = q.popleft()
        for d in range(4):
            n = nxt[d][p]
            if n >= 0 and dmin[n] is None:
                dmin[n] = dmin[p] + 1; q.append(n)
    shs = set(shel)

    def step(state, d):
        nx = nxt[d]; occ = set(state); out = []
        for p in sorted(state, key=keys[d].__getitem__):
            qq = nx[p]
            if qq >= 0 and qq not in occ:
                occ.remove(p); occ.add(qq); out.append(qq)
            else:
                out.append(p)
        return tuple(sorted(out))

    h = lambda s: max(dmin[p] for p in s)
    start = tuple(sorted(robots))
    best = {start: 0}
    heap = [(h(start), 0, start)]
    lastf = -1
    while heap:
        f, g, s = heapq.heappop(heap)
        if best.get(s) != g: continue
        if log and f != lastf:
            lastf = f; print("f", f, "closed", len(best), file=sys.stderr, flush=True)
        if all(p in shs for p in s): return g
        for d in range(4):
            t = step(s, d)
            if t not in best or best[t] > g + 1:
                best[t] = g + 1
                heapq.heappush(heap, (g + 1 + h(t), g + 1, t))
    raise Exception("none")


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    if sys.argv[1] == "ex":
        text = Path(__file__).with_name("example.txt").read_text()
    else:
        text = (root / "inputs/day10/puzzle_input.txt").read_text()
    blocks = text.strip().split("\n\n")
    idx = [int(x) for x in sys.argv[2:]] or range(len(blocks))
    for i in idx:
        print(i, region_min(blocks[i].splitlines(), log=True), flush=True)
