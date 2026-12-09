"""Advent of Code 2026, day 9: Peaceful Parlor."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day09" / "puzzle_input.txt"

# Directions: 0 = up, 1 = right, 2 = down, 3 = left.
DELTAS = [(-1, 0), (0, 1), (1, 0), (0, -1)]
SHAPES = {
    "|": frozenset({0, 2}),
    "-": frozenset({1, 3}),
    "F": frozenset({2, 1}),
    "7": frozenset({2, 3}),
    "L": frozenset({0, 1}),
    "J": frozenset({0, 3}),
}
SHAPE_OF = {dirs: s for s, dirs in SHAPES.items()}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def parse(text: str) -> list[str]:
    return [line for line in text.splitlines() if line.strip()]


def deduce(grid: list[str]) -> list[list[str]]:
    """Arc-consistency propagation over trace shapes (Part One).

    Each non-obstruction cell has a domain of possible shapes. Two neighbouring
    cells must agree on whether they connect across their shared edge; edges and
    obstructions never connect. Domains are pruned until nothing changes.
    """
    dom: dict[tuple[int, int], set[str]] = {}
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "#":
                continue
            dom[(r, c)] = {ch} if ch in SHAPES else set(SHAPES)

    def edge_options(cell: tuple[int, int], d: int) -> set[bool]:
        """Possible values for 'cell connects in direction d' seen from the other side."""
        r, c = cell
        dr, dc = DELTAS[d]
        nb = (r + dr, c + dc)
        if nb not in dom:
            return {False}
        back = (d + 2) % 4
        return {back in SHAPES[s] for s in dom[nb]}

    queue = list(dom)
    in_queue = set(queue)
    while queue:
        cell = queue.pop()
        in_queue.discard(cell)
        allowed = [edge_options(cell, d) for d in range(4)]
        new = {
            s for s in dom[cell] if all((d in SHAPES[s]) in allowed[d] for d in range(4))
        }
        if new != dom[cell]:
            if not new:
                raise ValueError(f"contradiction at {cell}")
            dom[cell] = new
            r, c = cell
            for dr, dc in DELTAS:
                nb = (r + dr, c + dc)
                if nb in dom and nb not in in_queue:
                    queue.append(nb)
                    in_queue.add(nb)

    out = [list(row) for row in grid]
    for (r, c), d in dom.items():
        if len(d) == 1:
            out[r][c] = next(iter(d))
    return out


class Contradiction(Exception):
    pass


class LoopSolver:
    """Find a single closed loop through every non-obstruction cell (Part Two).

    Every grid edge between two trace cells is a variable: on, off or unknown.
    Constraints: each cell has exactly two edges on, and the on-edges form one
    cycle. Propagation uses the degree rule plus the rule that an edge joining
    the two ends of the same path is off unless it closes the complete loop.
    The rest is depth-first search with an undo trail.
    """

    UNKNOWN, OFF, ON = -1, 0, 1

    def __init__(self, grid: list[str]):
        self.grid = grid
        self.cells: list[tuple[int, int]] = []
        index: dict[tuple[int, int], int] = {}
        for r, row in enumerate(grid):
            for c, ch in enumerate(row):
                if ch != "#":
                    index[(r, c)] = len(self.cells)
                    self.cells.append((r, c))
        self.n = len(self.cells)
        self.ea: list[int] = []
        self.eb: list[int] = []
        # nbr[cell][d] = edge id in direction d, or -1.
        self.nbr = [[-1] * 4 for _ in range(self.n)]
        self.inc: list[list[int]] = [[] for _ in range(self.n)]
        for i, (r, c) in enumerate(self.cells):
            for d in (1, 2):  # right, down: each edge created once
                dr, dc = DELTAS[d]
                j = index.get((r + dr, c + dc))
                if j is None:
                    continue
                e = len(self.ea)
                self.ea.append(i)
                self.eb.append(j)
                self.nbr[i][d] = e
                self.nbr[j][(d + 2) % 4] = e
                self.inc[i].append(e)
                self.inc[j].append(e)
        self.state = [self.UNKNOWN] * len(self.ea)
        self.on_cnt = [0] * self.n
        self.unk_cnt = [len(x) for x in self.inc]
        self.partner = list(range(self.n))  # other end of the path, valid for path ends
        self.total_on = 0
        self.trail: list[tuple] = []
        self.queue: list[int] = []
        self.index = index

    # --- core operations -------------------------------------------------

    def edge_between(self, a: int, b: int) -> int:
        ra, ca = self.cells[a]
        rb, cb = self.cells[b]
        for d, (dr, dc) in enumerate(DELTAS):
            if (ra + dr, ca + dc) == (rb, cb):
                return self.nbr[a][d]
        return -1

    def set_edge(self, e: int, val: int) -> None:
        cur = self.state[e]
        if cur != self.UNKNOWN:
            if cur != val:
                raise Contradiction
            return
        a, b = self.ea[e], self.eb[e]
        self.state[e] = val
        self.unk_cnt[a] -= 1
        self.unk_cnt[b] -= 1
        self.trail.append(("e", e))
        self.queue.append(a)
        self.queue.append(b)
        if val == self.OFF:
            return
        self.on_cnt[a] += 1
        self.on_cnt[b] += 1
        self.total_on += 1
        if self.on_cnt[a] > 2 or self.on_cnt[b] > 2:
            raise Contradiction
        pa, pb = self.partner[a], self.partner[b]
        if pa == b:
            # Closing a loop: only fine if it is the full loop.
            if self.total_on != self.n:
                raise Contradiction
            return
        self.trail.append(("p", pa, self.partner[pa]))
        self.trail.append(("p", pb, self.partner[pb]))
        self.partner[pa] = pb
        self.partner[pb] = pa
        if self.total_on < self.n - 1:
            e2 = self.edge_between(pa, pb)
            if e2 != -1 and self.state[e2] == self.UNKNOWN:
                self.set_edge(e2, self.OFF)

    def undo(self, mark: int) -> None:
        trail = self.trail
        while len(trail) > mark:
            item = trail.pop()
            if item[0] == "p":
                self.partner[item[1]] = item[2]
                continue
            e = item[1]
            a, b = self.ea[e], self.eb[e]
            if self.state[e] == self.ON:
                self.on_cnt[a] -= 1
                self.on_cnt[b] -= 1
                self.total_on -= 1
            self.unk_cnt[a] += 1
            self.unk_cnt[b] += 1
            self.state[e] = self.UNKNOWN

    def propagate(self) -> None:
        queue = self.queue
        while queue:
            i = queue.pop()
            on, unk = self.on_cnt[i], self.unk_cnt[i]
            if on > 2 or on + unk < 2:
                raise Contradiction
            if unk == 0:
                continue
            if on == 2:
                for e in self.inc[i]:
                    if self.state[e] == self.UNKNOWN:
                        self.set_edge(e, self.OFF)
            elif on + unk == 2:
                for e in self.inc[i]:
                    if self.state[e] == self.UNKNOWN:
                        self.set_edge(e, self.ON)

    # --- search ----------------------------------------------------------

    def load_givens(self) -> None:
        for i, (r, c) in enumerate(self.cells):
            ch = self.grid[r][c]
            if ch in SHAPES:
                dirs = SHAPES[ch]
                for d in range(4):
                    e = self.nbr[i][d]
                    want = d in dirs
                    if e == -1:
                        if want:
                            raise Contradiction  # given trace points at edge/obstruction
                        continue
                    self.set_edge(e, self.ON if want else self.OFF)
        for i in range(self.n):
            self.queue.append(i)
        self.propagate()

    def connected(self) -> bool:
        """All cells reachable through edges that are not off."""
        seen = bytearray(self.n)
        seen[0] = 1
        stack = [0]
        count = 1
        state, ea, eb, inc = self.state, self.ea, self.eb, self.inc
        while stack:
            i = stack.pop()
            for e in inc[i]:
                if state[e] == self.OFF:
                    continue
                j = eb[e] if ea[e] == i else ea[e]
                if not seen[j]:
                    seen[j] = 1
                    count += 1
                    stack.append(j)
        return count == self.n

    def choose(self) -> int:
        """Pick a path end with the fewest open edges; -1 if none."""
        best, best_unk = -1, 99
        for i in range(self.n):
            if self.on_cnt[i] == 1:
                u = self.unk_cnt[i]
                if u < best_unk:
                    best, best_unk = i, u
                    if u <= 2:
                        break
        return best

    def solve(self, find_all: bool = False, limit: int = 2) -> list[list[int]]:
        self.nodes = 0
        solutions: list[list[int]] = []
        self.load_givens()
        sys.setrecursionlimit(100000)

        def rec() -> bool:
            self.nodes += 1
            if self.total_on == self.n:
                solutions.append(list(self.state))
                return not find_all or len(solutions) >= limit
            if not self.connected():
                return False
            i = self.choose()
            if i == -1:
                # No path ends: pick any cell with open edges and branch on an edge.
                e = next(e for e in range(len(self.state)) if self.state[e] == self.UNKNOWN)
                options = [(e, self.ON), (e, self.OFF)]
            else:
                options = [(e, self.ON) for e in self.inc[i] if self.state[e] == self.UNKNOWN]
            for e, val in options:
                mark = len(self.trail)
                try:
                    self.set_edge(e, val)
                    self.propagate()
                    if rec():
                        return True
                except Contradiction:
                    pass
                self.queue.clear()
                self.undo(mark)
            return False

        rec()
        return solutions

    def board(self, state: list[int]) -> list[str]:
        out = [list(row) for row in self.grid]
        for i, (r, c) in enumerate(self.cells):
            dirs = frozenset(d for d in range(4) if self.nbr[i][d] != -1 and state[self.nbr[i][d]] == self.ON)
            out[r][c] = SHAPE_OF[dirs]
        return ["".join(row) for row in out]


def score(board) -> int:
    total = 0
    for r, row in enumerate(board):
        for c, ch in enumerate(row):
            if ch in COST:
                total += COST[ch] * (1 + r + 1000 * c)
    return total


def part1(text: str) -> int:
    return score(deduce(parse(text)))


def solve_loop(text: str, find_all: bool = False) -> tuple[list[list[str]], int]:
    solver = LoopSolver(parse(text))
    sols = solver.solve(find_all=find_all)
    return [solver.board(s) for s in sols], solver.nodes


def part2(text: str) -> int:
    boards, _ = solve_loop(text)
    if not boards:
        raise ValueError("no single loop found")
    return score(boards[0])


def main() -> None:
    text = INPUT.read_text()
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))


if __name__ == "__main__":
    main()
