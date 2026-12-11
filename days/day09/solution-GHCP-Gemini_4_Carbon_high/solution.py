from collections import deque
from pathlib import Path
import sys

N, S, W, E = 1, 2, 4, 8
ALL_DIRS = N | S | W | E

CHAR_TO_MASK = {
    "|": N | S,
    "-": W | E,
    "F": S | E,
    "7": S | W,
    "L": N | E,
    "J": N | W,
}
MASK_TO_CHAR = {mask: ch for ch, mask in CHAR_TO_MASK.items()}

BASE_COSTS = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

NEIGHBORS = (
    (-1, 0, N, S),
    (1, 0, S, N),
    (0, -1, W, E),
    (0, 1, E, W),
)


def parse_grid(text: str) -> list[list[str]]:
    return [list(line) for line in text.strip().splitlines() if line]


def deduce_traces(grid: list[list[str]]) -> list[list[str]]:
    rows = len(grid)
    cols = len(grid[0])
    result = [row[:] for row in grid]

    yes_mask = [[0] * cols for _ in range(rows)]
    no_mask = [[0] * cols for _ in range(rows)]
    queued = [[False] * cols for _ in range(rows)]
    queue: deque[tuple[int, int]] = deque()

    def add_constraint(r: int, c: int, bit: int, connected: bool) -> None:
        if result[r][c] == "#":
            assert not connected
            return
        if connected:
            yes_mask[r][c] |= bit
        else:
            no_mask[r][c] |= bit
        assert (yes_mask[r][c] & no_mask[r][c]) == 0
        if result[r][c] == "." and not queued[r][c]:
            if yes_mask[r][c].bit_count() == 2 or no_mask[r][c].bit_count() == 2:
                queued[r][c] = True
                queue.append((r, c))

    def propagate_from(r: int, c: int, mask: int) -> None:
        for dr, dc, my_dir, opp_dir in NEIGHBORS:
            nr, nc = r + dr, c + dc
            connected = bool(mask & my_dir)
            if 0 <= nr < rows and 0 <= nc < cols:
                add_constraint(nr, nc, opp_dir, connected)
            else:
                assert not connected

    for r in range(rows):
        for c in range(cols):
            if r == 0:
                add_constraint(r, c, N, False)
            if r == rows - 1:
                add_constraint(r, c, S, False)
            if c == 0:
                add_constraint(r, c, W, False)
            if c == cols - 1:
                add_constraint(r, c, E, False)

            ch = result[r][c]
            if ch == "#":
                propagate_from(r, c, 0)
            elif ch in CHAR_TO_MASK:
                mask = CHAR_TO_MASK[ch]
                yes_mask[r][c] |= mask
                no_mask[r][c] |= ALL_DIRS ^ mask
                propagate_from(r, c, mask)

    while queue:
        r, c = queue.popleft()
        if result[r][c] != ".":
            continue
        ym = yes_mask[r][c]
        nm = no_mask[r][c]
        assert (ym & nm) == 0
        if ym.bit_count() == 2:
            mask = ym
        else:
            assert nm.bit_count() == 2
            mask = ALL_DIRS ^ nm
        yes_mask[r][c] = mask
        no_mask[r][c] = ALL_DIRS ^ mask
        result[r][c] = MASK_TO_CHAR[mask]
        propagate_from(r, c, mask)

    return result


def print_time(grid: list[list[str]]) -> int:
    total = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            cost = BASE_COSTS.get(ch)
            if cost is not None:
                total += cost * (1 + r + 1000 * c)
    return total


class _Contradiction(Exception):
    pass


class _LoopState:
    def __init__(
        self,
        orig: list[list[str]],
        total_traces: int,
        h_edges: list[list[int | None]],
        v_edges: list[list[int | None]],
        end: list[int],
        plen: list[int],
        deg1: list[int],
    ) -> None:
        self.orig = orig
        self.rows = len(orig)
        self.cols = len(orig[0])
        self.total_traces = total_traces
        self.h_edges = h_edges
        self.v_edges = v_edges
        self.end = end
        self.plen = plen
        self.deg1 = deg1
        self.queue: deque[tuple[int, int]] = deque()

    def clone(self) -> "_LoopState":
        return _LoopState(
            self.orig,
            self.total_traces,
            [row[:] for row in self.h_edges],
            [row[:] for row in self.v_edges],
            self.end[:],
            self.plen[:],
            self.deg1[:],
        )

    def _edge_between(self, u: int, v: int) -> tuple[str, int, int] | None:
        ru, cu = divmod(u, self.cols)
        rv, cv = divmod(v, self.cols)
        if ru == rv and abs(cu - cv) == 1:
            return ("H", ru, max(cu, cv))
        if cu == cv and abs(ru - rv) == 1:
            return ("V", max(ru, rv), cu)
        return None

    def get_edge(self, kind: str, i: int, j: int) -> int | None:
        return self.h_edges[i][j] if kind == "H" else self.v_edges[i][j]

    def set_edge(self, kind: str, i: int, j: int, val: int) -> None:
        cur = self.get_edge(kind, i, j)
        if cur is not None:
            if cur != val:
                raise _Contradiction
            return
        if kind == "H":
            self.h_edges[i][j] = val
            if j - 1 >= 0:
                self.queue.append((i, j - 1))
            if j < self.cols:
                self.queue.append((i, j))
            if val == 1:
                if j == 0 or j == self.cols:
                    raise _Contradiction
                self._on_connect(i * self.cols + (j - 1), i * self.cols + j)
        else:
            self.v_edges[i][j] = val
            if i - 1 >= 0:
                self.queue.append((i - 1, j))
            if i < self.rows:
                self.queue.append((i, j))
            if val == 1:
                if i == 0 or i == self.rows:
                    raise _Contradiction
                self._on_connect((i - 1) * self.cols + j, i * self.cols + j)

    def _on_connect(self, u: int, v: int) -> None:
        self.deg1[u] += 1
        self.deg1[v] += 1
        if self.deg1[u] > 2 or self.deg1[v] > 2:
            raise _Contradiction
        eu = self.end[u]
        ev = self.end[v]
        if eu == v:
            if self.plen[u] + 1 != self.total_traces:
                raise _Contradiction
            return
        new_len = self.plen[u] + self.plen[v] + 1
        self.end[eu] = ev
        self.end[ev] = eu
        self.plen[eu] = new_len
        self.plen[ev] = new_len
        adj = self._edge_between(eu, ev)
        if adj is not None and self.get_edge(*adj) is None:
            if new_len + 1 < self.total_traces:
                self.set_edge(*adj, 0)
            elif new_len + 1 == self.total_traces:
                self.set_edge(*adj, 1)

    def propagate(self) -> None:
        while self.queue:
            r, c = self.queue.popleft()
            if self.orig[r][c] == "#":
                continue
            edges = (
                ("V", r, c, self.v_edges[r][c]),
                ("V", r + 1, c, self.v_edges[r + 1][c]),
                ("H", r, c, self.h_edges[r][c]),
                ("H", r, c + 1, self.h_edges[r][c + 1]),
            )
            ones = sum(1 for *_, v in edges if v == 1)
            zeros = sum(1 for *_, v in edges if v == 0)
            if ones > 2 or zeros > 2:
                raise _Contradiction
            if ones == 2 and zeros < 2:
                for kind, i, j, v in edges:
                    if v is None:
                        self.set_edge(kind, i, j, 0)
            elif zeros == 2 and ones < 2:
                for kind, i, j, v in edges:
                    if v is None:
                        self.set_edge(kind, i, j, 1)


def verify_single_loop(orig: list[list[str]], grid: list[list[str]]) -> None:
    rows, cols = len(orig), len(orig[0])
    start: tuple[int, int] | None = None
    total_traces = 0
    for r in range(rows):
        for c in range(cols):
            if orig[r][c] == "#":
                assert grid[r][c] == "#"
                continue
            total_traces += 1
            ch = grid[r][c]
            assert ch in CHAR_TO_MASK
            if orig[r][c] != ".":
                assert ch == orig[r][c]
            if start is None:
                start = (r, c)
            mask = CHAR_TO_MASK[ch]
            for dr, dc, my_dir, opp_dir in NEIGHBORS:
                nr, nc = r + dr, c + dc
                if mask & my_dir:
                    assert 0 <= nr < rows and 0 <= nc < cols
                    assert grid[nr][nc] in CHAR_TO_MASK
                    assert CHAR_TO_MASK[grid[nr][nc]] & opp_dir
                elif 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] in CHAR_TO_MASK:
                    assert not (CHAR_TO_MASK[grid[nr][nc]] & opp_dir)

    assert start is not None
    visited: set[tuple[int, int]] = set()
    prev: tuple[int, int] | None = None
    cur = start
    while True:
        visited.add(cur)
        r, c = cur
        mask = CHAR_TO_MASK[grid[r][c]]
        nbrs = [
            (r + dr, c + dc)
            for dr, dc, my_dir, _ in NEIGHBORS
            if mask & my_dir
        ]
        assert len(nbrs) == 2
        nxt = nbrs[0] if nbrs[0] != prev else nbrs[1]
        prev, cur = cur, nxt
        if cur == start:
            break
    assert len(visited) == total_traces


def repair_single_loop(grid: list[list[str]]) -> list[list[str]]:
    repaired_p1 = deduce_traces(grid)
    rows, cols = len(repaired_p1), len(repaired_p1[0])
    total_traces = sum(
        1 for r in range(rows) for c in range(cols) if repaired_p1[r][c] != "#"
    )
    ncells = rows * cols
    state = _LoopState(
        grid,
        total_traces,
        [[None] * (cols + 1) for _ in range(rows)],
        [[None] * cols for _ in range(rows + 1)],
        list(range(ncells)),
        [0] * ncells,
        [0] * ncells,
    )

    for r in range(rows):
        state.set_edge("H", r, 0, 0)
        state.set_edge("H", r, cols, 0)
    for c in range(cols):
        state.set_edge("V", 0, c, 0)
        state.set_edge("V", rows, c, 0)

    for r in range(rows):
        for c in range(cols):
            ch = repaired_p1[r][c]
            if ch == "#":
                state.set_edge("V", r, c, 0)
                state.set_edge("V", r + 1, c, 0)
                state.set_edge("H", r, c, 0)
                state.set_edge("H", r, c + 1, 0)
            elif ch in CHAR_TO_MASK:
                mask = CHAR_TO_MASK[ch]
                state.set_edge("V", r, c, 1 if (mask & N) else 0)
                state.set_edge("V", r + 1, c, 1 if (mask & S) else 0)
                state.set_edge("H", r, c, 1 if (mask & W) else 0)
                state.set_edge("H", r, c + 1, 1 if (mask & E) else 0)

    state.propagate()

    def search(st: _LoopState) -> _LoopState | None:
        branch_edge: tuple[str, int, int] | None = None
        for r in range(rows):
            for c in range(cols):
                if st.orig[r][c] == "#":
                    continue
                for kind, i, j in (
                    ("V", r, c),
                    ("V", r + 1, c),
                    ("H", r, c),
                    ("H", r, c + 1),
                ):
                    if st.get_edge(kind, i, j) is None:
                        if st.deg1[r * cols + c] == 1:
                            branch_edge = (kind, i, j)
                            break
                        if branch_edge is None:
                            branch_edge = (kind, i, j)
                if branch_edge is not None and st.deg1[r * cols + c] == 1:
                    break
            if branch_edge is not None and st.deg1[r * cols + c] == 1:
                break

        if branch_edge is None:
            return st

        kind, i, j = branch_edge
        for val in (1, 0):
            nxt = st.clone()
            try:
                nxt.set_edge(kind, i, j, val)
                nxt.propagate()
            except _Contradiction:
                continue
            solved = search(nxt)
            if solved is not None:
                return solved
        return None

    solved_state = search(state)
    assert solved_state is not None

    out: list[list[str]] = []
    for r in range(rows):
        row: list[str] = []
        for c in range(cols):
            if grid[r][c] == "#":
                row.append("#")
            else:
                mask = 0
                if solved_state.v_edges[r][c]:
                    mask |= N
                if solved_state.v_edges[r + 1][c]:
                    mask |= S
                if solved_state.h_edges[r][c]:
                    mask |= W
                if solved_state.h_edges[r][c + 1]:
                    mask |= E
                row.append(MASK_TO_CHAR[mask])
        out.append(row)

    verify_single_loop(grid, out)
    return out


def solve_part1(text: str) -> int:
    grid = parse_grid(text)
    repaired = deduce_traces(grid)
    return print_time(repaired)


def solve_part2(text: str) -> int:
    grid = parse_grid(text)
    repaired = repair_single_loop(grid)
    return print_time(repaired)


def _run_tests() -> None:
    ex1 = """...#..
......
F...F.
L..7..
......
...#.."""
    ex1_expected = """F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ"""
    ex1_p2_expected = """F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ"""
    repaired1 = deduce_traces(parse_grid(ex1))
    assert "\n".join("".join(r) for r in repaired1) == ex1_expected
    assert print_time(repaired1) == 290521
    repaired1_p2 = repair_single_loop(parse_grid(ex1))
    assert "\n".join("".join(r) for r in repaired1_p2) == ex1_p2_expected
    assert print_time(repaired1_p2) == 662985

    ex2 = """F-7
|#|
L-J"""
    assert solve_part1(ex2) == 50104
    assert solve_part2(ex2) == 50104

    ex3 = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""
    ex3_expected = """F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J"""
    ex3_p2_expected = """F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J"""
    repaired3 = deduce_traces(parse_grid(ex3))
    assert "\n".join("".join(r) for r in repaired3) == ex3_expected
    assert print_time(repaired3) == 1853455
    repaired3_p2 = repair_single_loop(parse_grid(ex3))
    assert "\n".join("".join(r) for r in repaired3_p2) == ex3_p2_expected
    assert print_time(repaired3_p2) == 2663193


def main() -> None:
    _run_tests()
    repo_root = Path(__file__).resolve().parents[3]
    input_path = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else repo_root / "inputs" / "day09" / "puzzle_input.txt"
    )
    text = input_path.read_text()
    print(f"Part 1: {solve_part1(text)}")
    print(f"Part 2: {solve_part2(text)}")


if __name__ == "__main__":
    main()
