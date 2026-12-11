from collections import deque
from pathlib import Path

CHARS = "|-F7LJ"
# Directions: (Up, Right, Down, Left)
MASKS = [
    (1, 0, 1, 0),  # |
    (0, 1, 0, 1),  # -
    (0, 1, 1, 0),  # F
    (0, 0, 1, 1),  # 7
    (1, 1, 0, 0),  # L
    (1, 0, 0, 1),  # J
]
BASE_TIMES = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

# Precompute allowed direction bitmasks (bit 0 = 0 allowed, bit 1 = 1 allowed) for each 6-bit state
DIR_ALLOW = [[0] * 4 for _ in range(64)]
for _s in range(64):
    for _d in range(4):
        _bits = 0
        for _i in range(6):
            if (_s >> _i) & 1:
                _bits |= 1 << MASKS[_i][_d]
        DIR_ALLOW[_s][_d] = _bits

REQ_TO_MASK = {}
for _r0 in range(4):
    for _r1 in range(4):
        for _r2 in range(4):
            for _r3 in range(4):
                _m = 0
                for _i in range(6):
                    if (
                        ((_r0 >> MASKS[_i][0]) & 1)
                        and ((_r1 >> MASKS[_i][1]) & 1)
                        and ((_r2 >> MASKS[_i][2]) & 1)
                        and ((_r3 >> MASKS[_i][3]) & 1)
                    ):
                        _m |= 1 << _i
                REQ_TO_MASK[(_r0, _r1, _r2, _r3)] = _m


def deduce_board(lines: list[str], avoid_subcycles: bool = False) -> list[str]:
    rows = len(lines)
    cols = len(lines[0])
    total_cells = rows * cols
    grid = [
        -1
        if lines[r][c] == "#"
        else (63 if lines[r][c] == "." else (1 << CHARS.index(lines[r][c])))
        for r in range(rows)
        for c in range(cols)
    ]
    total_traces = sum(1 for val in grid if val != -1)

    parent = list(range(total_cells))
    comp_size = [1 if val != -1 else 0 for val in grid]

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> bool:
        ra, rb = find(a), find(b)
        if ra == rb:
            return False
        if comp_size[ra] < comp_size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        comp_size[ra] += comp_size[rb]
        return True

    # Forced edge states: -1 unknown, 0 forced off, 1 forced on
    h_edge = [-1] * total_cells
    v_edge = [-1] * total_cells

    q = deque(i for i in range(total_cells) if grid[i] != -1)
    inq = [val != -1 for val in grid]

    def set_edge(u: int, v: int, is_h: bool, edge_idx: int, val: int) -> None:
        arr = h_edge if is_h else v_edge
        if arr[edge_idx] != -1:
            if arr[edge_idx] != val:
                raise ValueError(f"Conflicting edge between {u} and {v}")
            return
        arr[edge_idx] = val
        if val == 1 and not union(u, v) and comp_size[find(u)] < total_traces:
            raise ValueError(f"Premature subcycle closing between {u} and {v}")
        if not inq[v]:
            q.append(v)
            inq[v] = True

    while True:
        while q:
            idx = q.popleft()
            inq[idx] = False
            r, c = divmod(idx, cols)

            if r == 0 or grid[idx - cols] == -1:
                r0 = 1
            elif avoid_subcycles and v_edge[idx - cols] != -1:
                r0 = 1 << v_edge[idx - cols]
            else:
                r0 = DIR_ALLOW[grid[idx - cols]][2]

            if c == cols - 1 or grid[idx + 1] == -1:
                r1 = 1
            elif avoid_subcycles and h_edge[idx] != -1:
                r1 = 1 << h_edge[idx]
            else:
                r1 = DIR_ALLOW[grid[idx + 1]][3]

            if r == rows - 1 or grid[idx + cols] == -1:
                r2 = 1
            elif avoid_subcycles and v_edge[idx] != -1:
                r2 = 1 << v_edge[idx]
            else:
                r2 = DIR_ALLOW[grid[idx + cols]][0]

            if c == 0 or grid[idx - 1] == -1:
                r3 = 1
            elif avoid_subcycles and h_edge[idx - 1] != -1:
                r3 = 1 << h_edge[idx - 1]
            else:
                r3 = DIR_ALLOW[grid[idx - 1]][1]

            nm = grid[idx] & REQ_TO_MASK[(r0, r1, r2, r3)]
            if nm == 0:
                raise ValueError(f"Contradiction at ({r}, {c})")
            if nm != grid[idx]:
                grid[idx] = nm
                for ni in (
                    idx - cols if r > 0 else -1,
                    idx + 1 if c < cols - 1 else -1,
                    idx + cols if r < rows - 1 else -1,
                    idx - 1 if c > 0 else -1,
                ):
                    if ni != -1 and grid[ni] != -1 and not inq[ni]:
                        q.append(ni)
                        inq[ni] = True

            if avoid_subcycles:
                if r > 0 and grid[idx - cols] != -1 and v_edge[idx - cols] == -1:
                    da = DIR_ALLOW[grid[idx]][0]
                    if da in (1, 2):
                        set_edge(idx, idx - cols, False, idx - cols, 0 if da == 1 else 1)
                if c < cols - 1 and grid[idx + 1] != -1 and h_edge[idx] == -1:
                    da = DIR_ALLOW[grid[idx]][1]
                    if da in (1, 2):
                        set_edge(idx, idx + 1, True, idx, 0 if da == 1 else 1)
                if r < rows - 1 and grid[idx + cols] != -1 and v_edge[idx] == -1:
                    da = DIR_ALLOW[grid[idx]][2]
                    if da in (1, 2):
                        set_edge(idx, idx + cols, False, idx, 0 if da == 1 else 1)
                if c > 0 and grid[idx - 1] != -1 and h_edge[idx - 1] == -1:
                    da = DIR_ALLOW[grid[idx]][3]
                    if da in (1, 2):
                        set_edge(idx, idx - 1, True, idx - 1, 0 if da == 1 else 1)

        if not avoid_subcycles:
            break

        added = False
        for idx in range(total_cells):
            if grid[idx] == -1:
                continue
            r, c = divmod(idx, cols)
            if c < cols - 1 and grid[idx + 1] != -1 and h_edge[idx] == -1:
                ra = find(idx)
                if ra == find(idx + 1) and comp_size[ra] < total_traces:
                    h_edge[idx] = 0
                    added = True
                    for ni in (idx, idx + 1):
                        if not inq[ni]:
                            q.append(ni)
                            inq[ni] = True
            if r < rows - 1 and grid[idx + cols] != -1 and v_edge[idx] == -1:
                ra = find(idx)
                if ra == find(idx + cols) and comp_size[ra] < total_traces:
                    v_edge[idx] = 0
                    added = True
                    for ni in (idx, idx + cols):
                        if not inq[ni]:
                            q.append(ni)
                            inq[ni] = True
        if not added:
            break

    out = []
    for r in range(rows):
        row_chars = []
        for c in range(cols):
            m = grid[r * cols + c]
            if m == -1:
                row_chars.append("#")
            elif m.bit_count() == 1:
                row_chars.append(CHARS[m.bit_length() - 1])
            else:
                row_chars.append(".")
        out.append("".join(row_chars))
    return out


def verify_single_circuit(original: list[str], solved: list[str]) -> None:
    rows, cols = len(solved), len(solved[0])
    trace_cells = 0
    start = None
    for r in range(rows):
        for c in range(cols):
            orig_ch = original[r][c]
            ch = solved[r][c]
            if orig_ch != ".":
                assert ch == orig_ch, f"Mismatch at ({r}, {c}): {ch} != {orig_ch}"
            assert ch != ".", f"Undeduced cell remaining at ({r}, {c})"
            if ch != "#":
                trace_cells += 1
                if start is None:
                    start = (r, c)
                mask = MASKS[CHARS.index(ch)]
                for d, (dr, dc, opp) in enumerate([(-1, 0, 2), (0, 1, 3), (1, 0, 0), (0, -1, 1)]):
                    nr, nc = r + dr, c + dc
                    if mask[d]:
                        assert 0 <= nr < rows and 0 <= nc < cols
                        nch = solved[nr][nc]
                        assert nch in CHARS and MASKS[CHARS.index(nch)][opp] == 1

    assert start is not None
    visited = set()
    cur = start
    prev = None
    dirs = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    while True:
        assert cur not in visited
        visited.add(cur)
        r, c = cur
        mask = MASKS[CHARS.index(solved[r][c])]
        nxt = None
        for d, (dr, dc) in enumerate(dirs):
            if mask[d]:
                cand = (r + dr, c + dc)
                if cand != prev:
                    nxt = cand
                    break
        assert nxt is not None
        prev, cur = cur, nxt
        if cur == start:
            break
    assert len(visited) == trace_cells, f"Visited {len(visited)} of {trace_cells} traces"


def compute_print_time(board: list[str]) -> int:
    total = 0
    for r, row in enumerate(board):
        for c, ch in enumerate(row):
            base = BASE_TIMES.get(ch)
            if base is not None:
                total += base * (1 + r + 1000 * c)
    return total


def solve_part1(lines: list[str]) -> int:
    return compute_print_time(deduce_board(lines, avoid_subcycles=False))


def solve_part2(lines: list[str]) -> int:
    board = deduce_board(lines, avoid_subcycles=True)
    verify_single_circuit(lines, board)
    return compute_print_time(board)


def run_tests() -> None:
    ex1_in = [
        "...#..",
        "......",
        "F...F.",
        "L..7..",
        "......",
        "...#..",
    ]
    ex1_exp = [
        "F-7#F7",
        "L.....",
        "F..JF.",
        "L..7..",
        "F.....",
        "L-J#LJ",
    ]
    ex1_board = deduce_board(ex1_in)
    assert ex1_board == ex1_exp
    assert compute_print_time(ex1_board) == 290521

    ex1_p2_exp = [
        "F-7#F7",
        "L7|FJ|",
        "FJLJFJ",
        "L7F7L7",
        "FJ|L7|",
        "L-J#LJ",
    ]
    ex1_p2_board = deduce_board(ex1_in, avoid_subcycles=True)
    verify_single_circuit(ex1_in, ex1_p2_board)
    assert ex1_p2_board == ex1_p2_exp
    assert compute_print_time(ex1_p2_board) == 662985

    ex2_in = [
        "F-7",
        "|#|",
        "L-J",
    ]
    assert solve_part1(ex2_in) == 50104
    assert solve_part2(ex2_in) == 50104

    ex3_in = [
        "..........",
        ".|.F..|...",
        "..|....-..",
        "...L.F-..J",
        "L...#...-.",
        ".....-...|",
        "..7#L..|..",
        "|.........",
        "..||..-.-.",
        "..........",
    ]
    ex3_exp = [
        "F7F-.....7",
        "|||F..|L..",
        "..||FJL-..",
        "...LJF-..J",
        "L..7#L..-7",
        "F..JF-.F7|",
        "|F7#L..|||",
        "|||F...JLJ",
        "||||..---7",
        "LJLJL----J",
    ]
    ex3_board = deduce_board(ex3_in)
    assert ex3_board == ex3_exp
    assert compute_print_time(ex3_board) == 1853455

    ex3_p2_exp = [
        "F7F-7F7F-7",
        "|||FJ||L7|",
        "||||FJL-J|",
        "|LJLJF---J",
        "L--7#L---7",
        "F--JF-7F7|",
        "|F7#L7||||",
        "|||F7|LJLJ",
        "|||||L---7",
        "LJLJL----J",
    ]
    ex3_p2_board = deduce_board(ex3_in, avoid_subcycles=True)
    verify_single_circuit(ex3_in, ex3_p2_board)
    assert ex3_p2_board == ex3_p2_exp
    assert compute_print_time(ex3_p2_board) == 2663193


def main() -> None:
    run_tests()
    repo_root = Path(__file__).resolve().parents[3]
    input_path = repo_root / "inputs" / "day09" / "puzzle_input.txt"
    lines = input_path.read_text().splitlines()
    print(f"Part 1: {solve_part1(lines)}")
    print(f"Part 2: {solve_part2(lines)}")


if __name__ == "__main__":
    main()
