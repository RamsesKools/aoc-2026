"""Advent of Code 2026 day 09: Peaceful Parlor.

Part 1: each damaged '.' tile gets a domain of possible shapes. Domains are
narrowed by local constraints between neighbours (a trace connects in direction
d only if the neighbour in direction d connects back, and nothing connects to
'#' or off the board) until nothing changes. Tiles left with one shape are
deduced; their print time is added up.

Part 2: every tile must be a trace, and all traces must form one single closed
loop. Propagation (AC-3 over bitmask domains) is combined with depth-first
search on the most constrained tile. Any closed loop that does not cover every
trace is rejected.
"""

import sys
from pathlib import Path

SYMS = "|-FL7J#"
BIT = {s: 1 << i for i, s in enumerate(SYMS)}
ALL_TRACES = BIT["|"] | BIT["-"] | BIT["F"] | BIT["L"] | BIT["7"] | BIT["J"]
ALL = ALL_TRACES | BIT["#"]
BASE_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
CONN = {
    "|": {"N", "S"},
    "-": {"E", "W"},
    "F": {"S", "E"},
    "7": {"S", "W"},
    "L": {"N", "E"},
    "J": {"N", "W"},
    "#": set(),
}
OPP = {"N": "S", "S": "N", "E": "W", "W": "E"}
DELTA = {"N": (-1, 0), "S": (1, 0), "E": (0, 1), "W": (0, -1)}
DIRS = ("N", "S", "E", "W")


def _build_tables():
    """allow[d][m]: syms for a cell that are compatible with the neighbour in
    direction d having a domain mask m. allow_off[d]: syms with no connection
    in direction d (used at the board edge)."""
    allow = {}
    for d in DIRS:
        table = [0] * 128
        for m in range(128):
            bits = 0
            for s in SYMS:
                wants = d in CONN[s]
                for s2 in SYMS:
                    if m & BIT[s2] and ((OPP[d] in CONN[s2]) == wants):
                        bits |= BIT[s]
                        break
            table[m] = bits
        allow[d] = table
    allow_off = {d: sum(BIT[s] for s in SYMS if d not in CONN[s]) for d in DIRS}
    return allow, allow_off


ALLOW, ALLOW_OFF = _build_tables()


class Board:
    def __init__(self, grid):
        self.rows = len(grid)
        self.cols = len(grid[0])
        self.n = self.rows * self.cols
        self.grid = grid
        self.nbr = [[None] * 4 for _ in range(self.n)]
        for r in range(self.rows):
            for c in range(self.cols):
                i = r * self.cols + c
                for k, d in enumerate(DIRS):
                    dr, dc = DELTA[d]
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < self.rows and 0 <= nc < self.cols:
                        self.nbr[i][k] = nr * self.cols + nc
        self.init_dom = [0] * self.n
        for r in range(self.rows):
            for c in range(self.cols):
                ch = grid[r][c]
                i = r * self.cols + c
                dom = ALL_TRACES if ch == "." else BIT[ch]
                for k, d in enumerate(DIRS):
                    if self.nbr[i][k] is None:
                        dom &= ALLOW_OFF[d]
                self.init_dom[i] = dom

    def propagate(self, dom, queue):
        """AC-3: shrink domains until stable. Returns False on contradiction."""
        queue = list(queue)
        in_queue = set(queue)
        while queue:
            i = queue.pop()
            in_queue.discard(i)
            for k, d in enumerate(DIRS):
                # j is in direction d from i, so i is in direction OPP[d] from j.
                j = self.nbr[i][k]
                if j is None:
                    continue
                allowed_j = ALLOW[OPP[d]][dom[i]]
                nd = dom[j] & allowed_j
                if nd != dom[j]:
                    if nd == 0:
                        return False
                    dom[j] = nd
                    if j not in in_queue:
                        queue.append(j)
                        in_queue.add(j)
        return True

    def full_propagate(self, dom):
        queue = [i for i in range(self.n)]
        return self.propagate(dom, queue)

    def fixed(self, dom, i):
        return dom[i] & (dom[i] - 1) == 0

    def loop_ok(self, dom):
        """Reject closed loops (all cells fixed) that miss some trace."""
        total = self.trace_count
        visited = [False] * self.n
        for start in range(self.n):
            if visited[start] or not self.fixed(dom, start):
                continue
            if self.sym_at(dom, start) == "#":
                continue
            # Only cells whose two exits are both fixed traces can close a loop.
            # Walk in one direction from start; stop at any open end.
            path = [start]
            visited[start] = True
            prev = start
            cur = self.exit_towards(dom, start, None)
            closed = False
            while cur is not None:
                if cur == start:
                    closed = True
                    break
                if visited[cur]:
                    break
                path.append(cur)
                visited[cur] = True
                nxt = self.exit_towards(dom, cur, prev)
                prev, cur = cur, nxt
            if closed and len(path) != total:
                return False
        return True

    def sym_at(self, dom, i):
        return SYMS[dom[i].bit_length() - 1]

    def exit_towards(self, dom, i, came_from):
        """Return the fixed-trace neighbour that cell i connects to, other than
        came_from (None if i is not a fixed trace or the walk cannot continue)."""
        if not self.fixed(dom, i):
            return None
        sym = self.sym_at(dom, i)
        if sym == "#":
            return None
        for d in CONN[sym]:
            j = self.nbr[i][DIRS.index(d)]
            if j is None:
                return None
            if j != came_from and self.fixed(dom, j):
                return j
            if came_from is None and j is not None:
                return j
        return None

    def search(self, dom):
        # Pick the unresolved cell with the fewest options.
        best = None
        best_cnt = 99
        for i in range(self.n):
            m = dom[i]
            if m & (m - 1):
                cnt = bin(m).count("1")
                if cnt < best_cnt:
                    best_cnt = cnt
                    best = i
                    if cnt == 2:
                        break
        if best is None:
            # Everything fixed: valid if a single loop covers all traces.
            return dom if self.single_loop(dom) else None
        m = dom[best]
        for s in SYMS:
            if m & BIT[s]:
                nd = dom[:]
                nd[best] = BIT[s]
                if not self.propagate(nd, [best]):
                    continue
                if not self.loop_ok(nd):
                    continue
                res = self.search(nd)
                if res is not None:
                    return res
        return None

    def single_loop(self, dom):
        """All cells fixed: walk one loop from a trace and check it covers all traces."""
        if not self.loop_ok(dom):
            return False
        start = next((i for i in range(self.n) if self.sym_at(dom, i) != "#"), None)
        if start is None:
            return False
        length = 1
        prev, cur = start, self.exit_towards(dom, start, None)
        while cur is not None and cur != start:
            length += 1
            prev, cur = cur, self.exit_towards(dom, cur, prev)
        return cur == start and length == self.trace_count


def _shape_of(dom, i):
    return SYMS[dom[i].bit_length() - 1]


def _cells(grid):
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            yield r, c, ch


def deduce_part1(grid):
    """Return dict (row, col) -> shape for every tile whose shape is determined."""
    board = Board(grid)
    dom = board.init_dom[:]
    board.full_propagate(dom)
    out = {}
    for r in range(board.rows):
        for c in range(board.cols):
            i = r * board.cols + c
            if board.fixed(dom, i) and _shape_of(dom, i) != "#":
                out[(r, c)] = _shape_of(dom, i)
    return out


def print_time(shapes):
    total = 0
    for (r, c), sym in shapes.items():
        factor = 1 + r + 1000 * c
        total += BASE_TIME[sym] * factor
    return total


def solve_part1(text):
    grid = [line for line in text.splitlines() if line.strip()]
    return print_time(deduce_part1(grid))


def solve_part2(text):
    grid = [line for line in text.splitlines() if line.strip()]
    board = Board(grid)
    board.trace_count = sum(
        1 for row in grid for ch in row if ch != "#"
    )
    dom = board.init_dom[:]
    if not board.full_propagate(dom):
        raise RuntimeError("no solution: initial propagation failed")
    result = board.search(dom)
    if result is None:
        raise RuntimeError("no single loop found")
    shapes = {}
    for r in range(board.rows):
        for c in range(board.cols):
            i = r * board.cols + c
            s = _shape_of(result, i)
            if s != "#":
                shapes[(r, c)] = s
    return print_time(shapes)


def main():
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    else:
        path = Path(__file__).resolve().parents[3] / "inputs" / "day09" / "puzzle_input.txt"
    text = path.read_text()
    print(solve_part1(text))
    print(solve_part2(text))


if __name__ == "__main__":
    main()
