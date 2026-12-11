"""Part Two: complete every damaged trace so all traces form one closed loop.

Edge-variable model (each edge between adjacent cells is 0/1/unknown) with
  * degree rules: every trace cell has exactly two connections,
  * subtour rule: chains of 1-edges are tracked with endpoint links; an edge
    joining the two ends of one chain is forbidden unless it closes the full
    Hamiltonian loop,
and depth-first search with copying on top. The search keeps going after the
first solution (up to two) to confirm uniqueness.
"""
import sys
from pathlib import Path

COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
SHAPES = {"|": "UD", "-": "LR", "F": "DR", "7": "DL", "L": "UR", "J": "UL"}


class Board:
    def __init__(self, text):
        g = [list(l) for l in text.strip("\n").splitlines()]
        self.g = g
        h, w = len(g), len(g[0])
        self.h, self.w = h, w
        n = h * w
        self.ea, self.eb = [], []
        self.cell_edges = [[] for _ in range(n)]   # list of (dir, edge)
        self.edge_of = {}
        for r in range(h):
            for c in range(w):
                for d, (dr, dc) in (("R", (0, 1)), ("D", (1, 0))):
                    nr, nc = r + dr, c + dc
                    if nr < h and nc < w:
                        e = len(self.ea)
                        a, b = r * w + c, nr * w + nc
                        self.ea.append(a); self.eb.append(b)
                        self.cell_edges[a].append((d, e))
                        self.cell_edges[b].append(("L" if d == "R" else "U", e))
                        self.edge_of[(a, b)] = e
        self.cells = [i for i in range(n) if g[i // w][i % w] != "#"]
        self.ncells = len(self.cells)
        self.is_cell = [False] * n
        for i in self.cells:
            self.is_cell[i] = True

    def initial(self):
        h, w, g = self.h, self.w, self.g
        val = [-1] * len(self.ea)
        end = list(range(h * w))
        st = {"val": val, "end": end, "ones": 0}
        forced = []
        for e in range(len(self.ea)):
            a, b = self.ea[e], self.eb[e]
            if g[a // w][a % w] == "#" or g[b // w][b % w] == "#":
                forced.append((e, 0))
        for i in self.cells:
            ch = g[i // w][i % w]
            dirs = {d for d, _ in self.cell_edges[i]}
            if ch in SHAPES:
                for d in "UDLR":
                    if d not in dirs and d in SHAPES[ch]:
                        return None  # points off the board
                for d, e in self.cell_edges[i]:
                    forced.append((e, 1 if d in SHAPES[ch] else 0))
        return st if self.propagate(st, forced) else None

    def propagate(self, st, assigns):
        val, end = st["val"], st["end"]
        ea, eb, ce = self.ea, self.eb, self.cell_edges
        stack = list(assigns)
        queue = []
        while stack or queue:
            while stack:
                e, v = stack.pop()
                cur = val[e]
                if cur == v:
                    continue
                if cur != -1:
                    return False
                val[e] = v
                a, b = ea[e], eb[e]
                queue.append(a); queue.append(b)
                if v == 1:
                    st["ones"] += 1
                    if end[a] == b:  # closes a cycle
                        if st["ones"] != self.ncells:
                            return False
                        continue
                    x, y = end[a], end[b]
                    end[x] = y; end[y] = x
                    if st["ones"] + 1 < self.ncells:
                        k = (x, y) if x < y else (y, x)
                        e2 = self.edge_of.get(k)
                        if e2 is not None and val[e2] == -1:
                            stack.append((e2, 0))
            if queue:
                p = queue.pop()
                if not self.is_cell[p]:
                    continue
                ones = 0
                unk = []
                for _, e in ce[p]:
                    v = val[e]
                    if v == 1:
                        ones += 1
                    elif v == -1:
                        unk.append(e)
                if ones > 2 or ones + len(unk) < 2:
                    return False
                if unk:
                    if ones == 2:
                        stack.extend((e, 0) for e in unk)
                    elif ones + len(unk) == 2:
                        stack.extend((e, 1) for e in unk)
        return True

    def pick(self, st):
        val = st["val"]
        best, bscore = None, 99
        for p in self.cells:
            ones, unk = 0, []
            for _, e in self.cell_edges[p]:
                v = val[e]
                if v == 1:
                    ones += 1
                elif v == -1:
                    unk.append(e)
            if unk:
                score = len(unk) - ones
                if score < bscore:
                    best, bscore = unk[0], score
                    if score <= 0:
                        break
        return best

    def search(self, st, sols, limit=2, stats=None):
        e = self.pick(st)
        if e is None:
            sols.append(list(st["val"]))
            return
        for v in (1, 0):
            if len(sols) >= limit:
                return
            if stats is not None:
                stats["nodes"] += 1
            st2 = {"val": list(st["val"]), "end": list(st["end"]), "ones": st["ones"]}
            if self.propagate(st2, [(e, v)]):
                self.search(st2, sols, limit, stats)

    def render(self, val):
        w = self.w
        out = [row[:] for row in self.g]
        total = 0
        for p in self.cells:
            dirs = frozenset(d for d, e in self.cell_edges[p] if val[e] == 1)
            ch = next(k for k, s in SHAPES.items() if frozenset(s) == dirs)
            r, c = divmod(p, w)
            out[r][c] = ch
            total += COST[ch] * (1 + r + 1000 * c)
        return total, "\n".join("".join(row) for row in out)


def solve(text, limit=2):
    b = Board(text)
    st = b.initial()
    if st is None:
        return [], None, 0
    unknown = st["val"].count(-1)
    sols, stats = [], {"nodes": 0}
    sys.setrecursionlimit(100000)
    b.search(st, sols, limit, stats)
    return [b.render(s) for s in sols], unknown, stats["nodes"]
