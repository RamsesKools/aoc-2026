import sys
from collections import deque
from pathlib import Path

sys.setrecursionlimit(100000)
DELTA = [(-1, 0), (1, 0), (0, -1), (0, 1)]
OPP = [1, 0, 3, 2]
SHAPES = {"|": {0, 1}, "-": {2, 3}, "F": {1, 3}, "7": {1, 2}, "L": {0, 3}, "J": {0, 2}}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def propagate(poss, queue):
    """queue: cells to (re)check. Returns False on contradiction."""
    inq = set(queue)
    queue = deque(queue)
    while queue:
        pos = queue.popleft()
        inq.discard(pos)
        r, c = pos
        ps = poss[pos]
        keep = set()
        for s in ps:
            ok = True
            for d in range(4):
                nb = (r + DELTA[d][0], c + DELTA[d][1])
                nps = poss.get(nb)
                if d in SHAPES[s]:
                    if nps is None or not any(OPP[d] in SHAPES[t] for t in nps):
                        ok = False
                        break
                elif nps is not None and not any(OPP[d] not in SHAPES[t] for t in nps):
                    ok = False
                    break
            if ok:
                keep.add(s)
        if not keep:
            return False
        if keep != ps:
            poss[pos] = keep
            for d in range(4):
                nb = (r + DELTA[d][0], c + DELTA[d][1])
                if nb in poss and nb not in inq:
                    inq.add(nb)
                    queue.append(nb)
    return True


def has_short_loop(poss):
    n = len(poss)
    seen = set()
    for start, ps in poss.items():
        if start in seen or len(ps) != 1:
            continue
        # walk from start along determined cells
        # find a cycle: follow direction until return or hit undetermined
        (s,) = ps
        d0 = min(SHAPES[s])
        path = [start]
        cur, came = start, None
        # walk forward
        d = d0
        length = 1
        seen.add(start)
        cur = (start[0] + DELTA[d][0], start[1] + DELTA[d][1])
        came = OPP[d]
        closed = False
        while True:
            if cur == start:
                closed = True
                break
            cp = poss[cur]
            if len(cp) != 1:
                break
            (t,) = cp
            seen.add(cur)
            length += 1
            (nd,) = SHAPES[t] - {came}
            cur = (cur[0] + DELTA[nd][0], cur[1] + DELTA[nd][1])
            came = OPP[nd]
        if closed and length < n:
            return True
    return False


def search(poss, sols, limit=2):
    if has_short_loop(poss):
        return
    und = [(len(v), k) for k, v in poss.items() if len(v) > 1]
    if not und:
        sols.append(poss)
        return
    _, pos = min(und)
    for s in sorted(poss[pos]):
        new = dict(poss)
        new[pos] = {s}
        r, c = pos
        q = [pos] + [(r + dr, c + dc) for dr, dc in DELTA if (r + dr, c + dc) in poss]
        if propagate(new, q):
            search(new, sols, limit)
            if len(sols) >= limit:
                return


def solve(text, limit=2):
    grid = [l for l in text.split("\n") if l.strip()]
    poss = {}
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch != "#":
                poss[(r, c)] = set(SHAPES) if ch == "." else {ch}
    if not propagate(poss, list(poss)):
        return None, 0
    sols = []
    search(poss, sols, limit)
    res = []
    for sol in sols:
        res.append(sum(COST[next(iter(v))] * (1 + r + 1000 * c) for (r, c), v in sol.items()))
    return res, len(sols)


EX = [
    ("...#..\n......\nF...F.\nL..7..\n......\n...#..", 662985),
    ("..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n.....-...|\n..7#L..|..\n|.........\n..||..-.-.\n..........", 2663193),
]
if __name__ == "__main__":
    for t, w in EX:
        print("example", solve(t), w)
    root = Path(__file__).resolve().parents[3]
    print("part2:", solve((root / "inputs/day09/puzzle_input.txt").read_text()))
