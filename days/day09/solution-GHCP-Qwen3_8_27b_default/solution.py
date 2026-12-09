"""Day 9 - Peaceful Parlor.

Part 1: deduce as many damaged traces as possible and sum their print times.
Part 2: complete every damaged trace so that all traces form a single closed
circuit (one 2-regular connected loop), then sum the print times.

A trace connects in exactly two directions; connections between adjacent
trace tiles are mutual (if A connects toward B, B connects back).  We model
each tile with two sets: `on` (directions decided to connect) and `off`
(directions decided not to connect).  Unit propagation enforces the
"exactly two connections" rule, and a backtracking search with union-find
premature-cycle pruning completes the loop.
"""
import sys
import time
import itertools
import math
from collections import deque

U, D, L, R = 0, 1, 2, 3
ALL = (U, D, L, R)
DD = {U: (-1, 0), D: (1, 0), L: (0, -1), R: (0, 1)}
OPP = {U: D, D: U, L: R, R: L}
SHAPE_DIRS = {'|': {U, D}, '-': {L, R}, 'F': {D, R}, '7': {D, L}, 'L': {U, R}, 'J': {U, L}}
DIRECTIONS_FOR_SHAPE = {frozenset(v): k for k, v in SHAPE_DIRS.items()}
BASE = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}


def _comb(n, k):
    if k < 0 or k > n:
        return 0
    return math.comb(n, k)


def _build(lines):
    rows = len(lines)
    cols = max(len(r) for r in lines)
    is_trace = [[lines[r][c] != '#' for c in range(cols)] for r in range(rows)]
    on = [[set() for _ in range(cols)] for _ in range(rows)]
    off = [[set() for _ in range(cols)] for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            ch = lines[r][c]
            if ch == '#':
                continue
            for d in ALL:
                dr, dc = DD[d]; nr, nc = r + dr, c + dc
                if nr < 0 or nr >= rows or nc < 0 or nc >= cols or lines[nr][nc] == '#':
                    off[r][c].add(d)
            if ch in SHAPE_DIRS:
                for d in SHAPE_DIRS[ch]:
                    on[r][c].add(d)
                for d in ALL:
                    if d not in SHAPE_DIRS[ch]:
                        off[r][c].add(d)
    total_trace = sum(1 for r in range(rows) for c in range(cols) if is_trace[r][c])
    return rows, cols, is_trace, on, off, total_trace


def _propagate_only(rows, cols, is_trace, on, off):
    """Unit propagation of the 'exactly two connections' rule (no search)."""
    q = deque((r, c) for r in range(rows) for c in range(cols) if is_trace[r][c])
    while q:
        r, c = q.popleft()
        if len(on[r][c]) > 2 or len(off[r][c]) > 2:
            return
        if len(off[r][c]) == 2:
            for d in ALL:
                if d not in off[r][c] and d not in on[r][c]:
                    on[r][c].add(d)
                    q.append((r, c))
        if len(on[r][c]) == 2:
            for d in ALL:
                if d not in on[r][c] and d not in off[r][c]:
                    off[r][c].add(d)
                    q.append((r, c))
        for d in ALL:
            dr, dc = DD[d]; nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols and is_trace[nr][nc]):
                continue
            od = OPP[d]
            if d in on[r][c] and od not in on[nr][nc] and od not in off[nr][nc]:
                on[nr][nc].add(od); q.append((nr, nc))
            if d in off[r][c] and od not in off[nr][nc] and od not in on[nr][nc]:
                off[nr][nc].add(od); q.append((nr, nc))


def solve_part1(lines):
    """Deduce as many damaged traces as possible and sum their print times."""
    rows, cols, is_trace, on, off, _ = _build(lines)
    _propagate_only(rows, cols, is_trace, on, off)
    total = 0
    for r in range(rows):
        for c in range(cols):
            if is_trace[r][c] and len(on[r][c]) == 2:
                shape = DIRECTIONS_FOR_SHAPE[frozenset(on[r][c])]
                total += BASE[shape] * (1 + r + 1000 * c)
    return total


def solve_part2(lines):
    """Complete every damaged trace into a single closed loop; sum print times."""
    rows, cols, is_trace, on, off, total_trace = _build(lines)

    # Union-find over the on-graph (physical connections).  A correct
    # premature-cycle prune requires the on-graph to stay a forest until the
    # very last edge closes the whole loop, so we keep a count of connected
    # components and prune any branch that closes a smaller sub-cycle.
    parent = [[-1 for _ in range(cols)] for _ in range(rows)]
    sz = [[0 for _ in range(cols)] for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if is_trace[r][c]:
                sz[r][c] = 1
    trail = []
    ncomps = [total_trace]
    unioned = set()  # physical edges already merged, so we never double-union

    def find(r, c):
        while parent[r][c] != -1:
            r, c = parent[r][c]
        return (r, c)

    def union_edge(r, c, nr, nc):
        ra = find(r, c); rb = find(nr, nc)
        if ra == rb:
            return True  # closing a cycle
        if sz[ra[0]][ra[1]] < sz[rb[0]][rb[1]]:
            ra, rb = rb, ra
        trail.append(('pf', rb[0], rb[1], parent[rb[0]][rb[1]]))
        parent[rb[0]][rb[1]] = ra
        trail.append(('sz', ra[0], ra[1], sz[ra[0]][ra[1]]))
        sz[ra[0]][ra[1]] += sz[rb[0]][rb[1]]
        old = ncomps[0]; ncomps[0] -= 1
        trail.append(('mc', old))
        return False

    # returns True=changed, False=no-change, None=conflict
    def set_on(r, c, d):
        if d in on[r][c]:
            return False
        if len(on[r][c]) >= 2 or d in off[r][c]:
            return None
        on[r][c].add(d)
        trail.append(('on', r, c, d))
        dr, dc = DD[d]; nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and is_trace[nr][nc]:
            od = OPP[d]
            if od in on[nr][nc]:  # edge is now complete on both ends
                idx = r * cols + c; nidx = nr * cols + nc
                key = (idx, nidx) if idx < nidx else (nidx, idx)
                if key not in unioned:
                    unioned.add(key)
                    trail.append(('un', key))
                    if union_edge(r, c, nr, nc):
                        rr, cc = find(r, c)
                        if sz[rr][cc] != total_trace:
                            return None  # premature cycle (not the whole loop)
        return True

    def set_off(r, c, d):
        if d in off[r][c]:
            return False
        if d in on[r][c]:
            return None
        off[r][c].add(d)
        trail.append(('off', r, c, d))
        return True

    def undo(mark):
        while len(trail) > mark:
            op = trail.pop(); t = op[0]
            if t == 'on':
                on[op[1]][op[2]].discard(op[3])
            elif t == 'off':
                off[op[1]][op[2]].discard(op[3])
            elif t == 'pf':
                parent[op[1]][op[2]] = op[3]
            elif t == 'sz':
                sz[op[1]][op[2]] = op[3]
            elif t == 'mc':
                ncomps[0] = op[1]
            elif t == 'un':
                unioned.discard(op[1])

    q = deque()

    def propagate():
        while q:
            r, c = q.popleft()
            if len(on[r][c]) > 2 or len(off[r][c]) > 2:
                return False
            if len(off[r][c]) == 2:
                for d in ALL:
                    if d not in off[r][c] and set_on(r, c, d) is None:
                        return False
            if len(on[r][c]) == 2:
                for d in ALL:
                    if d not in on[r][c] and set_off(r, c, d) is None:
                        return False
            if len(on[r][c]) > 2 or len(off[r][c]) > 2:
                return False
            for d in ALL:
                dr, dc = DD[d]; nr, nc = r + dr, c + dc
                if not (0 <= nr < rows and 0 <= nc < cols and is_trace[nr][nc]):
                    continue
                od = OPP[d]
                if d in on[r][c]:
                    res = set_on(nr, nc, od)
                    if res is None:
                        return False
                    if res:
                        q.append((nr, nc))
                elif d in off[r][c]:
                    res = set_off(nr, nc, od)
                    if res is None:
                        return False
                    if res:
                        q.append((nr, nc))
        return True

    for r in range(rows):
        for c in range(cols):
            if is_trace[r][c]:
                q.append((r, c))
    if not propagate():
        return None

    # Flat trace-cell layout for the cheap "catch-up" union pass that runs
    # after each propagation: any complete on-edge the incremental trigger
    # missed is merged here so the component count stays exact.
    N = rows * cols
    flat_trace = [r * cols + c for r in range(rows) for c in range(cols) if is_trace[r][c]]
    fr = [0] * N
    fc = [0] * N
    flat_neigh = [[] for _ in range(N)]
    for i in flat_trace:
        r, c = i // cols, i % cols
        fr[i] = r
        fc[i] = c
        for d in ALL:
            dr, dc = DD[d]; nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and is_trace[nr][nc]:
                flat_neigh[i].append((nr * cols + nc, d))

    def catch_up():
        """Merge every complete on-edge not yet merged; prune a small cycle."""
        for i in flat_trace:
            ri, ci = fr[i], fc[i]
            oi = on[ri][ci]
            for (j, d) in flat_neigh[i]:
                if d not in oi:
                    continue
                key = (i, j) if i < j else (j, i)
                if key not in unioned:
                    unioned.add(key)
                    trail.append(('un', key))
                    if union_edge(fr[i], fc[i], fr[j], fc[j]):
                        rr, cc = find(fr[i], fc[i])
                        if sz[rr][cc] != total_trace:
                            return False
        return True

    undetermined = [(r, c) for r in range(rows) for c in range(cols)
                    if is_trace[r][c] and len(on[r][c]) != 2]

    def pick_cell():
        target = None; best = 99
        for (r, c) in undetermined:
            if len(on[r][c]) == 2:
                continue
            need = 2 - len(on[r][c])
            nf = 4 - len(on[r][c]) - len(off[r][c])
            combos = _comb(nf, need)
            if combos == 0:
                return None
            if combos < best:
                best = combos; target = (r, c)
                if best == 1:
                    break
        return target

    def _single_cycle():
        """Every trace tile must be reachable from any other (one loop)."""
        start = None
        for r in range(rows):
            for c in range(cols):
                if is_trace[r][c]:
                    start = (r, c); break
            if start is not None:
                break
        seen = set(); dq = deque([start]); visited = 0
        while dq:
            r, c = dq.popleft()
            if (r, c) in seen:
                continue
            seen.add((r, c)); visited += 1
            for d in on[r][c]:
                dr, dc = DD[d]; nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and is_trace[nr][nc] and OPP[d] in on[nr][nc] and (nr, nc) not in seen:
                    dq.append((nr, nc))
        return visited == total_trace

    def backtrack(depth):
        target = pick_cell()
        if target is None:
            if not catch_up():
                return False
            return _single_cycle()
        r, c = target
        fd = [d for d in ALL if d not in on[r][c] and d not in off[r][c]]
        need = 2 - len(on[r][c])
        if need < 0 or len(fd) < need:
            return False
        for combo in itertools.combinations(fd, need):
            mark = len(trail)
            q.clear()
            ok = True
            for d in combo:
                if set_on(r, c, d) is None:
                    ok = False; break
            if ok:
                for d in fd:
                    if d not in combo and set_off(r, c, d) is None:
                        ok = False; break
            if ok:
                q.append((r, c))
                ok = propagate()
            if ok and catch_up() and backtrack(depth + 1):
                return True
            undo(mark)
        return False

    if not backtrack(0):
        return None

    total = 0
    for r in range(rows):
        for c in range(cols):
            if is_trace[r][c]:
                if len(on[r][c]) != 2:
                    return None
                shape = DIRECTIONS_FOR_SHAPE[frozenset(on[r][c])]
                total += BASE[shape] * (1 + r + 1000 * c)
    return total




def _read_input(path):
    with open(path) as f:
        lines = [ln.rstrip('\n') for ln in f]
    while lines and lines[-1] == '':
        lines.pop()
    return lines


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else 'inputs/day09/puzzle_input.txt'
    lines = _read_input(path)
    t0 = time.time()
    part1 = solve_part1(lines)
    part2 = solve_part2(lines)
    print(part1)
    print(part2)
    sys.stderr.write(f"done in {time.time()-t0:.2f}s\n")


if __name__ == '__main__':
    main()
