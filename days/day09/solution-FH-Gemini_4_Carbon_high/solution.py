from collections import deque
from pathlib import Path

# Directions: (N, E, S, W)
TILES: dict[str, tuple[int, int, int, int]] = {
    "|": (1, 0, 1, 0),
    "-": (0, 1, 0, 1),
    "F": (0, 1, 1, 0),
    "7": (0, 0, 1, 1),
    "L": (1, 1, 0, 0),
    "J": (1, 0, 0, 1),
}
INV_TILES: dict[tuple[int, int, int, int], str] = {v: k for k, v in TILES.items()}
BASE_COSTS: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def parse_grid(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def deduce_local(grid: list[str]) -> list[str]:
    rows = len(grid)
    cols = len(grid[0])

    # H[r][c]: horizontal edge between (r, c-1) and (r, c), r in [0, rows), c in [0, cols]
    # V[r][c]: vertical edge between (r-1, c) and (r, c), r in [0, rows], c in [0, cols)
    H: list[list[int | None]] = [[None] * (cols + 1) for _ in range(rows)]
    V: list[list[int | None]] = [[None] * cols for _ in range(rows + 1)]

    for r in range(rows):
        H[r][0] = 0
        H[r][cols] = 0
    for c in range(cols):
        V[0][c] = 0
        V[rows][c] = 0

    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch == "#":
                V[r][c] = 0
                H[r][c + 1] = 0
                V[r + 1][c] = 0
                H[r][c] = 0
            elif ch in TILES:
                n, e, s, w = TILES[ch]
                V[r][c] = n
                H[r][c + 1] = e
                V[r + 1][c] = s
                H[r][c] = w

    in_queue = [[False] * cols for _ in range(rows)]
    q: deque[tuple[int, int]] = deque()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == ".":
                q.append((r, c))
                in_queue[r][c] = True

    def push(rr: int, cc: int) -> None:
        if 0 <= rr < rows and 0 <= cc < cols and grid[rr][cc] == "." and not in_queue[rr][cc]:
            in_queue[rr][cc] = True
            q.append((rr, cc))

    while q:
        r, c = q.popleft()
        in_queue[r][c] = False
        edges = (V[r][c], H[r][c + 1], V[r + 1][c], H[r][c])
        if None not in edges:
            continue
        ones = edges.count(1)
        zeros = edges.count(0)
        fill: int | None = None
        if ones == 2:
            fill = 0
        elif zeros == 2:
            fill = 1

        if fill is not None:
            if V[r][c] is None:
                V[r][c] = fill
                push(r - 1, c)
            if H[r][c + 1] is None:
                H[r][c + 1] = fill
                push(r, c + 1)
            if V[r + 1][c] is None:
                V[r + 1][c] = fill
                push(r + 1, c)
            if H[r][c] is None:
                H[r][c] = fill
                push(r, c - 1)

    result: list[str] = []
    for r in range(rows):
        row_chars: list[str] = []
        for c in range(cols):
            if grid[r][c] == "#":
                row_chars.append("#")
            else:
                edges = (V[r][c], H[r][c + 1], V[r + 1][c], H[r][c])
                if None not in edges:
                    row_chars.append(INV_TILES[edges])  # type: ignore[index]
                else:
                    row_chars.append(".")
        result.append("".join(row_chars))
    return result


def deduce_single_loop(grid: list[str]) -> list[str]:
    rows = len(grid)
    cols = len(grid[0])
    total_traces = sum(1 for r in range(rows) for c in range(cols) if grid[r][c] != "#")

    H: list[list[int | None]] = [[None] * (cols + 1) for _ in range(rows)]
    V: list[list[int | None]] = [[None] * cols for _ in range(rows + 1)]

    for r in range(rows):
        H[r][0] = 0
        H[r][cols] = 0
    for c in range(cols):
        V[0][c] = 0
        V[rows][c] = 0

    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch == "#":
                V[r][c] = 0
                H[r][c + 1] = 0
                V[r + 1][c] = 0
                H[r][c] = 0
            elif ch in TILES:
                n, e, s, w = TILES[ch]
                V[r][c] = n
                H[r][c + 1] = e
                V[r + 1][c] = s
                H[r][c] = w

    num_cells = rows * cols
    end = list(range(num_cells))
    plen = [1] * num_cells

    for r in range(rows):
        for c in range(1, cols):
            if H[r][c] == 1:
                u, v = r * cols + (c - 1), r * cols + c
                if end[u] != v:
                    eu, ev = end[u], end[v]
                    nl = plen[u] + plen[v]
                    end[eu], end[ev] = ev, eu
                    plen[eu] = plen[ev] = nl

    for r in range(1, rows):
        for c in range(cols):
            if V[r][c] == 1:
                u, v = (r - 1) * cols + c, r * cols + c
                if end[u] != v:
                    eu, ev = end[u], end[v]
                    nl = plen[u] + plen[v]
                    end[eu], end[ev] = ev, eu
                    plen[eu] = plen[ev] = nl

    def search(
        H_cur: list[list[int | None]],
        V_cur: list[list[int | None]],
        end_cur: list[int],
        plen_cur: list[int],
    ) -> tuple[list[list[int | None]], list[list[int | None]]] | None:
        q: deque[tuple[int, int]] = deque()
        in_q = [[False] * cols for _ in range(rows)]
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != "#":
                    q.append((r, c))
                    in_q[r][c] = True

        def push_cell(rr: int, cc: int) -> None:
            if 0 <= rr < rows and 0 <= cc < cols and grid[rr][cc] != "#" and not in_q[rr][cc]:
                in_q[rr][cc] = True
                q.append((rr, cc))

        def check_endpoint_forbid(cell_id: int) -> None:
            other = end_cur[cell_id]
            if other == cell_id or plen_cur[cell_id] >= total_traces:
                return
            r1, c1 = divmod(cell_id, cols)
            r2, c2 = divmod(other, cols)
            if r1 == r2 and abs(c1 - c2) == 1:
                mc = max(c1, c2)
                if H_cur[r1][mc] is None:
                    H_cur[r1][mc] = 0
                    push_cell(r1, c1)
                    push_cell(r2, c2)
            elif c1 == c2 and abs(r1 - r2) == 1:
                mr = max(r1, r2)
                if V_cur[mr][c1] is None:
                    V_cur[mr][c1] = 0
                    push_cell(r1, c1)
                    push_cell(r2, c2)

        def connect(u: int, v: int) -> bool:
            if end_cur[u] == v:
                return plen_cur[u] == total_traces
            eu, ev = end_cur[u], end_cur[v]
            nl = plen_cur[u] + plen_cur[v]
            end_cur[eu], end_cur[ev] = ev, eu
            plen_cur[eu] = plen_cur[ev] = nl
            check_endpoint_forbid(eu)
            return True

        for cell_id in range(num_cells):
            r, c = divmod(cell_id, cols)
            if grid[r][c] != "#":
                check_endpoint_forbid(cell_id)

        while q:
            r, c = q.popleft()
            in_q[r][c] = False
            ed = (V_cur[r][c], H_cur[r][c + 1], V_cur[r + 1][c], H_cur[r][c])
            ones = ed.count(1)
            zeros = ed.count(0)
            if ones > 2 or zeros > 2:
                return None
            if None not in ed:
                continue
            fill = 0 if ones == 2 else (1 if zeros == 2 else None)
            if fill is None:
                continue

            if V_cur[r][c] is None:
                V_cur[r][c] = fill
                push_cell(r - 1, c)
                if fill == 1 and not connect((r - 1) * cols + c, r * cols + c):
                    return None
            if H_cur[r][c + 1] is None:
                H_cur[r][c + 1] = fill
                push_cell(r, c + 1)
                if fill == 1 and not connect(r * cols + c, r * cols + (c + 1)):
                    return None
            if V_cur[r + 1][c] is None:
                V_cur[r + 1][c] = fill
                push_cell(r + 1, c)
                if fill == 1 and not connect(r * cols + c, (r + 1) * cols + c):
                    return None
            if H_cur[r][c] is None:
                H_cur[r][c] = fill
                push_cell(r, c - 1)
                if fill == 1 and not connect(r * cols + (c - 1), r * cols + c):
                    return None

        # Check if any undecided edge remains; if so, branch on it
        branch_edge: tuple[str, int, int] | None = None
        for r in range(rows):
            for c in range(1, cols):
                if H_cur[r][c] is None:
                    branch_edge = ("H", r, c)
                    break
            if branch_edge is not None:
                break
        if branch_edge is None:
            for r in range(1, rows):
                for c in range(cols):
                    if V_cur[r][c] is None:
                        branch_edge = ("V", r, c)
                        break
                if branch_edge is not None:
                    break

        if branch_edge is None:
            return H_cur, V_cur

        kind, br, bc = branch_edge
        for val in (1, 0):
            H_next = [row[:] for row in H_cur]
            V_next = [row[:] for row in V_cur]
            end_next = end_cur[:]
            plen_next = plen_cur[:]
            if kind == "H":
                H_next[br][bc] = val
                u, v = br * cols + (bc - 1), br * cols + bc
            else:
                V_next[br][bc] = val
                u, v = (br - 1) * cols + bc, br * cols + bc
            if val == 1:
                if end_next[u] == v:
                    if plen_next[u] != total_traces:
                        continue
                else:
                    eu, ev = end_next[u], end_next[v]
                    nl = plen_next[u] + plen_next[v]
                    end_next[eu], end_next[ev] = ev, eu
                    plen_next[eu] = plen_next[ev] = nl
            res = search(H_next, V_next, end_next, plen_next)
            if res is not None:
                return res
        return None

    solved = search(H, V, end, plen)
    if solved is None:
        raise ValueError("No valid single-loop repair found")
    H_sol, V_sol = solved

    result: list[str] = []
    for r in range(rows):
        row_chars: list[str] = []
        for c in range(cols):
            if grid[r][c] == "#":
                row_chars.append("#")
            else:
                edges = (V_sol[r][c], H_sol[r][c + 1], V_sol[r + 1][c], H_sol[r][c])
                row_chars.append(INV_TILES[edges])  # type: ignore[index]
        result.append("".join(row_chars))

    validate_single_loop(grid, result)
    return result


def validate_single_loop(original: list[str], repaired: list[str]) -> None:
    rows = len(original)
    cols = len(original[0])
    start: tuple[int, int] | None = None
    trace_count = 0

    for r in range(rows):
        for c in range(cols):
            orig = original[r][c]
            rep = repaired[r][c]
            if orig == "#":
                assert rep == "#"
            else:
                assert rep in TILES
                if orig != ".":
                    assert rep == orig
                trace_count += 1
                if start is None:
                    start = (r, c)

    if start is None:
        return

    deltas = [(-1, 0, 2), (0, 1, 3), (1, 0, 0), (0, -1, 1)]
    for r in range(rows):
        for c in range(cols):
            ch = repaired[r][c]
            if ch == "#":
                continue
            pat = TILES[ch]
            for d_idx, (dr, dc, opp) in enumerate(deltas):
                if pat[d_idx] == 1:
                    nr, nc = r + dr, c + dc
                    assert 0 <= nr < rows and 0 <= nc < cols
                    nch = repaired[nr][nc]
                    assert nch in TILES
                    assert TILES[nch][opp] == 1

    prev: tuple[int, int] | None = None
    curr = start
    visited = 0
    while True:
        visited += 1
        r, c = curr
        pat = TILES[repaired[r][c]]
        neighbors = [
            (r + dr, c + dc)
            for d_idx, (dr, dc, _) in enumerate(deltas)
            if pat[d_idx] == 1
        ]
        nxt = neighbors[0] if neighbors[0] != prev else neighbors[1]
        prev, curr = curr, nxt
        if curr == start:
            break

    assert visited == trace_count, f"Loop visited {visited} of {trace_count} traces"


def print_time(grid: list[str]) -> int:
    total = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            cost = BASE_COSTS.get(ch)
            if cost is not None:
                pos_factor = 1 + r + 1000 * c
                total += cost * pos_factor
    return total


def solve_part1(text: str) -> int:
    grid = parse_grid(text)
    repaired = deduce_local(grid)
    return print_time(repaired)


def solve_part2(text: str) -> int:
    grid = parse_grid(text)
    repaired = deduce_single_loop(grid)
    return print_time(repaired)


def _run_tests() -> None:
    ex1 = """
...#..
......
F...F.
L..7..
......
...#..
"""
    ex2 = """
F-7
|#|
L-J
"""
    ex3 = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""
    assert solve_part1(ex1) == 290521
    assert solve_part1(ex2) == 50104
    assert solve_part1(ex3) == 1853455
    assert solve_part2(ex1) == 662985
    assert solve_part2(ex2) == 50104
    assert solve_part2(ex3) == 2663193


def main() -> None:
    _run_tests()
    repo_root = Path(__file__).resolve().parents[3]
    input_path = repo_root / "inputs" / "day09" / "puzzle_input.txt"
    text = input_path.read_text(encoding="utf-8")
    ans1 = solve_part1(text)
    ans2 = solve_part2(text)
    print(f"Part 1: {ans1}")
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
