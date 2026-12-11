from pathlib import Path

SHAPES: dict[str, tuple[int, int, int, int]] = {
    "|": (1, 0, 1, 0),  # (U, R, D, L)
    "-": (0, 1, 0, 1),
    "F": (0, 1, 1, 0),
    "7": (0, 0, 1, 1),
    "L": (1, 1, 0, 0),
    "J": (1, 0, 0, 1),
}

BASE_PRINT_TIME: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

DIRS: list[tuple[int, int]] = [(-1, 0), (0, 1), (1, 0), (0, -1)]
OPP: list[int] = [2, 3, 0, 1]


def parse_grid(text: str) -> list[str]:
    return [line.strip() for line in text.strip().splitlines() if line.strip()]


def deduce_local(grid: list[str]) -> list[str]:
    rows, cols = len(grid), len(grid[0])
    g = [list(row) for row in grid]

    # Track queue of unknown cells whose neighborhoods may allow deduction
    in_queue = [[False] * cols for _ in range(rows)]
    queue: list[tuple[int, int]] = []
    for r in range(rows):
        for c in range(cols):
            if g[r][c] == ".":
                queue.append((r, c))
                in_queue[r][c] = True

    idx = 0
    while idx < len(queue):
        r, c = queue[idx]
        idx += 1
        in_queue[r][c] = False
        if g[r][c] != ".":
            continue

        must_connect = 0
        must_not = 0
        for d, (dr, dc) in enumerate(DIRS):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols) or g[nr][nc] == "#":
                must_not |= 1 << d
            elif g[nr][nc] != ".":
                if SHAPES[g[nr][nc]][OPP[d]] == 1:
                    must_connect |= 1 << d
                else:
                    must_not |= 1 << d

        candidates = [
            shape
            for shape, bits in SHAPES.items()
            if all(
                (not (must_connect & (1 << d)) or bits[d] == 1)
                and (not (must_not & (1 << d)) or bits[d] == 0)
                for d in range(4)
            )
        ]

        if len(candidates) == 0:
            raise ValueError(f"Contradiction at ({r}, {c})")

        if len(candidates) == 1:
            g[r][c] = candidates[0]
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and g[nr][nc] == "." and not in_queue[nr][nc]:
                    queue.append((nr, nc))
                    in_queue[nr][nc] = True

    return ["".join(row) for row in g]


def print_time(grid: list[str]) -> int:
    total = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in BASE_PRINT_TIME:
                total += BASE_PRINT_TIME[ch] * (1 + r + 1000 * c)
    return total


def solve_part1(text: str) -> int:
    grid = parse_grid(text)
    deduced = deduce_local(grid)
    return print_time(deduced)


def deduce_single_loop(grid: list[str]) -> list[str]:
    rows, cols = len(grid), len(grid[0])
    total_traces = sum(ch != "#" for row in grid for ch in row)

    # edge[r][c][d]: -1 unknown, 0 no connection, 1 connection
    edge = [[[-1] * 4 for _ in range(cols)] for _ in range(rows)]
    deg_yes = [[0] * cols for _ in range(rows)]
    deg_no = [[0] * cols for _ in range(rows)]

    # Path endpoint tracking for YES-edge chains
    other: dict[tuple[int, int], tuple[int, int]] = {}
    plen: dict[tuple[int, int], int] = {}
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "#":
                other[(r, c)] = (r, c)
                plen[(r, c)] = 1

    cell_queue: list[tuple[int, int]] = []
    in_cell_queue = [[False] * cols for _ in range(rows)]

    def enqueue_cell(r: int, c: int) -> None:
        if not in_cell_queue[r][c]:
            in_cell_queue[r][c] = True
            cell_queue.append((r, c))

    def set_edge(r: int, c: int, d: int, val: int) -> None:
        cur = edge[r][c][d]
        if cur != -1:
            if cur != val:
                raise ValueError(f"Edge conflict at ({r}, {c}) dir {d}")
            return

        edge[r][c][d] = val
        if val == 1:
            deg_yes[r][c] += 1
            if deg_yes[r][c] > 2:
                raise ValueError(f"Degree > 2 at ({r}, {c})")
        else:
            deg_no[r][c] += 1
            if deg_no[r][c] > 2:
                raise ValueError(f"Too many blocked edges at ({r}, {c})")
        enqueue_cell(r, c)

        nr, nc = r + DIRS[d][0], c + DIRS[d][1]
        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
            edge[nr][nc][OPP[d]] = val
            if val == 1:
                deg_yes[nr][nc] += 1
                if deg_yes[nr][nc] > 2:
                    raise ValueError(f"Degree > 2 at ({nr}, {nc})")
                u, v = (r, c), (nr, nc)
                eu, ev = other[u], other[v]
                if eu == v:
                    if plen[u] != total_traces:
                        raise ValueError(f"Premature loop of length {plen[u]} < {total_traces}")
                else:
                    new_len = plen[u] + plen[v]
                    other[eu] = ev
                    other[ev] = eu
                    plen[eu] = new_len
                    plen[ev] = new_len
            else:
                deg_no[nr][nc] += 1
                if deg_no[nr][nc] > 2:
                    raise ValueError(f"Too many blocked edges at ({nr}, {nc})")
            enqueue_cell(nr, nc)
        elif val == 1:
            raise ValueError(f"Connection into wall/obstruction from ({r}, {c}) dir {d}")

    # Initialize borders, obstructions, and undamaged traces
    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch == "#":
                continue
            for d, (dr, dc) in enumerate(DIRS):
                nr, nc = r + dr, c + dc
                if not (0 <= nr < rows and 0 <= nc < cols) or grid[nr][nc] == "#":
                    set_edge(r, c, d, 0)
            if ch in SHAPES:
                bits = SHAPES[ch]
                for d in range(4):
                    set_edge(r, c, d, bits[d])

    # Track undecided interior edges (stored once via right/down direction)
    undecided: list[tuple[int, int, int]] = [
        (r, c, d)
        for r in range(rows)
        for c in range(cols)
        if grid[r][c] != "#"
        for d in (1, 2)
        if edge[r][c][d] == -1
    ]

    def drain_degree_queue() -> bool:
        progressed = False
        idx = 0
        while idx < len(cell_queue):
            r, c = cell_queue[idx]
            idx += 1
            in_cell_queue[r][c] = False
            if deg_yes[r][c] + deg_no[r][c] == 4:
                continue
            if deg_yes[r][c] == 2:
                for d in range(4):
                    if edge[r][c][d] == -1:
                        set_edge(r, c, d, 0)
                        progressed = True
            elif deg_no[r][c] == 2:
                for d in range(4):
                    if edge[r][c][d] == -1:
                        set_edge(r, c, d, 1)
                        progressed = True
        cell_queue.clear()
        return progressed

    while True:
        drain_degree_queue()
        next_undecided: list[tuple[int, int, int]] = []
        loop_blocked = False
        for r, c, d in undecided:
            if edge[r][c][d] != -1:
                continue
            nr, nc = r + DIRS[d][0], c + DIRS[d][1]
            # If both endpoints belong to the same open path shorter than all traces,
            # connecting them would close a premature loop, so this edge is forbidden.
            if (
                deg_yes[r][c] < 2
                and deg_yes[nr][nc] < 2
                and other[(r, c)] == (nr, nc)
                and plen[(r, c)] < total_traces
            ):
                set_edge(r, c, d, 0)
                loop_blocked = True
            else:
                next_undecided.append((r, c, d))
        undecided = next_undecided
        if not loop_blocked:
            break

    tuple_to_shape = {bits: shape for shape, bits in SHAPES.items()}
    result: list[str] = []
    for r in range(rows):
        row_chars: list[str] = []
        for c in range(cols):
            if grid[r][c] == "#":
                row_chars.append("#")
            elif -1 not in edge[r][c]:
                row_chars.append(tuple_to_shape[tuple(edge[r][c])])
            else:
                row_chars.append(".")
        result.append("".join(row_chars))
    return result


def verify_single_loop(original: list[str], repaired: list[str]) -> None:
    rows, cols = len(original), len(original[0])
    total_traces = 0
    start: tuple[int, int] | None = None

    for r in range(rows):
        for c in range(cols):
            orig = original[r][c]
            rep = repaired[r][c]
            if orig == "#":
                assert rep == "#", f"Obstruction modified at ({r}, {c})"
                continue
            assert rep in SHAPES, f"Unresolved tile at ({r}, {c}): {rep}"
            if orig != ".":
                assert rep == orig, f"Undamaged tile modified at ({r}, {c})"
            total_traces += 1
            if start is None:
                start = (r, c)
            bits = SHAPES[rep]
            for d, (dr, dc) in enumerate(DIRS):
                nr, nc = r + dr, c + dc
                if bits[d] == 1:
                    assert 0 <= nr < rows and 0 <= nc < cols, f"Out of bounds at ({r}, {c})"
                    assert repaired[nr][nc] in SHAPES, f"Connects to obstruction at ({r}, {c})"
                    assert SHAPES[repaired[nr][nc]][OPP[d]] == 1, f"Mismatched edge at ({r}, {c})"

    assert start is not None
    visited = 0
    prev: tuple[int, int] | None = None
    cur = start
    while True:
        visited += 1
        r, c = cur
        bits = SHAPES[repaired[r][c]]
        nxt: tuple[int, int] | None = None
        for d, (dr, dc) in enumerate(DIRS):
            if bits[d] == 1:
                cand = (r + dr, c + dc)
                if cand != prev:
                    nxt = cand
                    break
        assert nxt is not None
        prev, cur = cur, nxt
        if cur == start:
            break
    assert visited == total_traces, f"Loop covers {visited} of {total_traces} traces"


def solve_part2(text: str) -> int:
    grid = parse_grid(text)
    repaired = deduce_single_loop(grid)
    verify_single_loop(grid, repaired)
    return print_time(repaired)


def run_tests() -> None:
    ex1 = """
...#..
......
F...F.
L..7..
......
...#..
"""
    ex1_expected = """
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ
"""
    assert deduce_local(parse_grid(ex1)) == parse_grid(ex1_expected)
    assert solve_part1(ex1) == 290521

    ex1_p2_expected = """
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ
"""
    assert deduce_single_loop(parse_grid(ex1)) == parse_grid(ex1_p2_expected)
    assert solve_part2(ex1) == 662985

    ex2 = """
F-7
|#|
L-J
"""
    assert solve_part1(ex2) == 50104
    assert solve_part2(ex2) == 50104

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
    ex3_expected = """
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J
"""
    assert deduce_local(parse_grid(ex3)) == parse_grid(ex3_expected)
    assert solve_part1(ex3) == 1853455

    ex3_p2_expected = """
F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J
"""
    assert deduce_single_loop(parse_grid(ex3)) == parse_grid(ex3_p2_expected)
    assert solve_part2(ex3) == 2663193


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day09" / "puzzle_input.txt"
    text = input_path.read_text()
    print(f"Part 1: {solve_part1(text)}")
    print(f"Part 2: {solve_part2(text)}")


if __name__ == "__main__":
    main()
