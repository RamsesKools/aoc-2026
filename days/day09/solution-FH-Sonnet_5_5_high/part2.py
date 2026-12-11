import sys
from pathlib import Path
sys.setrecursionlimit(100000)
COST = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
SH = {'|': 'UD', '-': 'LR', 'F': 'DR', '7': 'DL', 'L': 'UR', 'J': 'UL'}
FROM = {frozenset(v): k for k, v in SH.items()}


def solve2(text):
    grid = [l for l in text.split('\n') if l.strip()]
    H, W = len(grid), len(grid[0])
    valid = [grid[r][c] != '#' for r in range(H) for c in range(W)]
    N = sum(valid)
    # edge ids: cell*2 (right), cell*2+1 (down); only if both cells valid
    E = [-1] * (2 * H * W)   # -1 nonexistent, 0 unknown, 1 on, 2 off
    ends = {}
    for r in range(H):
        for c in range(W):
            i = r * W + c
            if not valid[i]:
                continue
            if c + 1 < W and valid[i + 1]:
                E[2 * i] = 0; ends[2 * i] = (i, i + 1)
            if r + 1 < H and valid[i + W]:
                E[2 * i + 1] = 0; ends[2 * i + 1] = (i, i + W)
    inc = [[] for _ in range(H * W)]
    for e, (a, b) in ends.items():
        inc[a].append(e); inc[b].append(e)
    deg = [0] * (H * W)
    other = list(range(H * W))
    trail = []
    state = {'on': 0}

    def setE(e, v):
        trail.append((0, e, E[e]))
        E[e] = v

    def setother(x, v):
        trail.append((1, x, other[x]))
        other[x] = v

    def undo(mark, on0):
        while len(trail) > mark:
            k, x, old = trail.pop()
            if k == 0:
                E[x] = old
            elif k == 1:
                other[x] = old
            else:
                deg[x] = old
        state['on'] = on0

    def setdeg(x, v):
        trail.append((2, x, deg[x]))
        deg[x] = v

    def propagate(queue):
        # queue of edges to turn on/off: (e, v)
        cells = []
        while queue:
            e, v = queue.pop()
            if E[e] == v:
                continue
            if E[e] != 0:
                return False
            a, b = ends[e]
            if v == 1:
                oa, ob = other[a], other[b]
                if oa == b:  # closes loop
                    if state['on'] + 1 != N:
                        return False
                else:
                    setother(oa, ob); setother(ob, oa)
                setE(e, 1); state['on'] += 1
                setdeg(a, deg[a] + 1); setdeg(b, deg[b] + 1)
                if oa != b:
                    # edge between oa and ob must be off unless completing
                    for f in inc[oa]:
                        x, y = ends[f]
                        if (x == ob or y == ob) and E[f] == 0 and state['on'] + 1 < N:
                            queue.append((f, 2))
            else:
                setE(e, 2)
            cells.append(a); cells.append(b)
            while cells:
                x = cells.pop()
                on = 0; unk = []
                for f in inc[x]:
                    if E[f] == 1: on += 1
                    elif E[f] == 0: unk.append(f)
                if on > 2 or on + len(unk) < 2:
                    return False
                if on == 2:
                    for f in unk: queue.append((f, 2))
                elif on + len(unk) == 2:
                    for f in unk: queue.append((f, 1))
        return True

    # initial constraints from given chars
    q = []
    for r in range(H):
        for c in range(W):
            i = r * W + c
            ch = grid[r][c]
            if ch in '#.':
                continue
            want = set(SH[ch])
            for d, (dr, dc, f) in {'U': (-1, 0, None), 'D': (1, 0, None), 'L': (0, -1, None), 'R': (0, 1, None)}.items():
                if d == 'R': f = 2 * i
                elif d == 'D': f = 2 * i + 1
                elif d == 'L': f = 2 * (i - 1) if c > 0 else None
                else: f = 2 * (i - W) + 1 if r > 0 else None
                if f is None or f < 0 or E[f] == -1:
                    if d in want:
                        return None
                    continue
                q.append((f, 1 if d in want else 2))
    # dedupe conflicts handled by propagate
    ok = propagate(q)
    assert ok
    # all valid cells need degree exactly 2: propagate via cell checks
    q = []
    for i in range(H * W):
        if valid[i]:
            on = sum(E[f] == 1 for f in inc[i]); unk = [f for f in inc[i] if E[f] == 0]
            if on + len(unk) == 2:
                q += [(f, 1) for f in unk]
            elif on == 2:
                q += [(f, 2) for f in unk]
            elif on + len(unk) < 2:
                raise ValueError
    assert propagate(q)
    while True:
        # fixpoint on all cells
        q = []
        for i in range(H * W):
            if valid[i]:
                on = 0; unk = []
                for f in inc[i]:
                    if E[f] == 1: on += 1
                    elif E[f] == 0: unk.append(f)
                if unk and on + len(unk) == 2: q += [(f, 1) for f in unk]
                elif unk and on == 2: q += [(f, 2) for f in unk]
        if not q: break
        assert propagate(q)
    print('on', state['on'], 'N', N, 'unknown', sum(1 for e in ends if E[e] == 0), file=sys.stderr)

    sols = []

    def search():
        if state['on'] == N:
            sols.append(list(E)); return True
        # pick cell with on==1 and unknown edges, else any unknown edge
        best = None
        for e in ends:
            if E[e] == 0:
                a, b = ends[e]
                sc = (deg[a] == 1) + (deg[b] == 1)
                if best is None or sc > best[0]:
                    best = (sc, e)
                    if sc == 2: break
        e = best[1]
        for v in (1, 2):
            mark = len(trail); on0 = state['on']
            if propagate([(e, v)]) and search():
                return True
            undo(mark, on0)
        return False

    if not search():
        return None
    Es = sols[0]
    total = 0
    for r in range(H):
        for c in range(W):
            i = r * W + c
            if not valid[i]: continue
            s = set()
            if Es[2 * i] == 1: s.add('R')
            if Es[2 * i + 1] == 1: s.add('D')
            if c > 0 and i - 1 >= 0 and Es[2 * (i - 1)] == 1: s.add('L')
            if r > 0 and Es[2 * (i - W) + 1] == 1: s.add('U')
            total += COST[FROM[frozenset(s)]] * (1 + r + 1000 * c)
    return total


if __name__ == '__main__':
    ex1 = "F-7#F7\nL.....\nF..JF.\nL..7..\nF.....\nL-J#LJ\n"
    ex3 = "..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n.....-...|\n..7#L..|..\n|.........\n..||..-.-.\n..........\n"
    print(solve2(ex1), 662985)
    print(solve2(ex3), 2663193)
    p = Path(__file__).resolve().parents[3] / 'inputs/day09/puzzle_input.txt'
    print(solve2(p.read_text()))
