from pathlib import Path

# Directions: 0=Up, 1=Right, 2=Down, 3=Left
DIRS = ((-1, 0), (0, 1), (1, 0), (0, -1))
OPP = (2, 3, 0, 1)

CHAR_TO_MASK = {
    "|": 0b0101,
    "-": 0b1010,
    "F": 0b0110,
    "7": 0b1100,
    "L": 0b0011,
    "J": 0b1001,
}
MASK_TO_CHAR = {mask: ch for ch, mask in CHAR_TO_MASK.items()}

BASE_PRINT_TIME = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def deduce_local(grid: list[str]) -> list[str]:
    height = len(grid)
    width = len(grid[0])
    g = [list(row) for row in grid]

    in_queue = [[False] * width for _ in range(height)]
    queue: list[tuple[int, int]] = []
    for r in range(height):
        for c in range(width):
            if g[r][c] == ".":
                in_queue[r][c] = True
                queue.append((r, c))

    while queue:
        r, c = queue.pop()
        in_queue[r][c] = False
        if g[r][c] != ".":
            continue

        yes_mask = 0
        no_mask = 0
        yes_count = 0
        no_count = 0

        for d, (dr, dc) in enumerate(DIRS):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < height and 0 <= nc < width) or g[nr][nc] == "#":
                no_mask |= 1 << d
                no_count += 1
            elif g[nr][nc] != ".":
                if (CHAR_TO_MASK[g[nr][nc]] >> OPP[d]) & 1:
                    yes_mask |= 1 << d
                    yes_count += 1
                else:
                    no_mask |= 1 << d
                    no_count += 1

        if yes_count > 2 or no_count > 2:
            raise ValueError(f"Contradiction at ({r}, {c})")

        if yes_count == 2:
            g[r][c] = MASK_TO_CHAR[yes_mask]
        elif no_count == 2:
            g[r][c] = MASK_TO_CHAR[0b1111 ^ no_mask]
        else:
            continue

        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < height and 0 <= nc < width and g[nr][nc] == "." and not in_queue[nr][nc]:
                in_queue[nr][nc] = True
                queue.append((nr, nc))

    return ["".join(row) for row in g]


def deduce_single_loop(grid: list[str]) -> list[str]:
    height = len(grid)
    width = len(grid[0])
    n_cells = height * width
    is_wall = [grid[r][c] == "#" for r in range(height) for c in range(width)]
    total_traces = sum(not w for w in is_wall)

    nbr = [[-1] * 4 for _ in range(n_cells)]
    for r in range(height):
        for c in range(width):
            u = r * width + c
            if is_wall[u]:
                continue
            for d, (dr, dc) in enumerate(DIRS):
                nr, nc = r + dr, c + dc
                if 0 <= nr < height and 0 <= nc < width and not is_wall[nr * width + nc]:
                    nbr[u][d] = nr * width + nc

    edge: list[list[int | None]] = [[None] * 4 for _ in range(n_cells)]
    yes_cnt = [0] * n_cells
    no_cnt = [0] * n_cells
    other_end = list(range(n_cells))
    path_len = [1] * n_cells

    queue: list[tuple[int, int, int]] = []
    for r in range(height):
        for c in range(width):
            u = r * width + c
            if is_wall[u]:
                continue
            ch = grid[r][c]
            for d in range(4):
                if nbr[u][d] == -1:
                    queue.append((u, d, 0))
            if ch in CHAR_TO_MASK:
                m = CHAR_TO_MASK[ch]
                for d in range(4):
                    queue.append((u, d, (m >> d) & 1))

    def set_half_edge(u: int, d: int, val: int) -> None:
        cur = edge[u][d]
        if cur is not None:
            if cur != val:
                raise ValueError(f"Contradiction at cell {u}, dir {d}")
            return
        edge[u][d] = val
        if val == 1:
            yes_cnt[u] += 1
            if yes_cnt[u] > 2:
                raise ValueError(f"Degree > 2 at cell {u}")
            if yes_cnt[u] == 2:
                for dd in range(4):
                    if edge[u][dd] is None:
                        queue.append((u, dd, 0))
        else:
            no_cnt[u] += 1
            if no_cnt[u] > 2:
                raise ValueError(f"Blocked > 2 at cell {u}")
            if no_cnt[u] == 2:
                for dd in range(4):
                    if edge[u][dd] is None:
                        queue.append((u, dd, 1))

    while queue:
        u, d, val = queue.pop()
        if edge[u][d] is not None:
            if edge[u][d] != val:
                raise ValueError(f"Contradiction at cell {u}, dir {d}")
            continue

        v = nbr[u][d]
        set_half_edge(u, d, val)
        if v != -1:
            set_half_edge(v, OPP[d], val)
            if val == 1:
                if other_end[u] == v:
                    if path_len[u] != total_traces:
                        raise ValueError(f"Premature loop of length {path_len[u]} != {total_traces}")
                else:
                    eu = other_end[u]
                    ev = other_end[v]
                    new_len = path_len[eu] + path_len[ev]
                    other_end[eu] = ev
                    other_end[ev] = eu
                    path_len[eu] = new_len
                    path_len[ev] = new_len
                    if new_len < total_traces:
                        for dd in range(4):
                            if nbr[eu][dd] == ev and edge[eu][dd] is None:
                                queue.append((eu, dd, 0))

    result: list[str] = []
    for r in range(height):
        row = []
        for c in range(width):
            u = r * width + c
            if is_wall[u]:
                row.append("#")
            elif yes_cnt[u] == 2 and no_cnt[u] == 2:
                m = sum((edge[u][d] << d) for d in range(4))
                row.append(MASK_TO_CHAR[m])
            else:
                raise ValueError(f"Undetermined cell at ({r}, {c}); backtracking needed")
        result.append("".join(row))

    verify_single_loop(grid, result)
    return result


def verify_single_loop(original: list[str], solved: list[str]) -> None:
    height = len(original)
    width = len(original[0])
    assert len(solved) == height and all(len(row) == width for row in solved)

    start = None
    trace_count = 0
    for r in range(height):
        for c in range(width):
            orig_ch = original[r][c]
            ch = solved[r][c]
            if orig_ch == "#":
                assert ch == "#"
                continue
            assert ch in CHAR_TO_MASK
            if orig_ch != ".":
                assert ch == orig_ch
            trace_count += 1
            if start is None:
                start = (r, c)
            m = CHAR_TO_MASK[ch]
            for d, (dr, dc) in enumerate(DIRS):
                bit = (m >> d) & 1
                nr, nc = r + dr, c + dc
                if not (0 <= nr < height and 0 <= nc < width) or solved[nr][nc] == "#":
                    assert bit == 0
                else:
                    nm = CHAR_TO_MASK[solved[nr][nc]]
                    assert bit == ((nm >> OPP[d]) & 1)

    assert start is not None
    visited = 0
    curr = start
    prev = None
    while True:
        visited += 1
        r, c = curr
        m = CHAR_TO_MASK[solved[r][c]]
        next_cell = None
        for d, (dr, dc) in enumerate(DIRS):
            if (m >> d) & 1:
                cand = (r + dr, c + dc)
                if cand != prev:
                    next_cell = cand
                    break
        assert next_cell is not None
        prev, curr = curr, next_cell
        if curr == start:
            break
    assert visited == trace_count, f"Visited {visited} != total traces {trace_count}"


def print_time(grid: list[str]) -> int:
    total = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            base = BASE_PRINT_TIME.get(ch)
            if base is not None:
                total += base * (1 + r + 1000 * c)
    return total


def solve_part1(grid: list[str]) -> int:
    return print_time(deduce_local(grid))


def solve_part2(grid: list[str]) -> int:
    return print_time(deduce_single_loop(grid))


def run_tests() -> None:
    ex1_in = [
        "...#..",
        "......",
        "F...F.",
        "L..7..",
        "......",
        "...#..",
    ]
    ex1_p1_exp = [
        "F-7#F7",
        "L.....",
        "F..JF.",
        "L..7..",
        "F.....",
        "L-J#LJ",
    ]
    ex1_p2_exp = [
        "F-7#F7",
        "L7|FJ|",
        "FJLJFJ",
        "L7F7L7",
        "FJ|L7|",
        "L-J#LJ",
    ]
    assert deduce_local(ex1_in) == ex1_p1_exp
    assert solve_part1(ex1_in) == 290521
    assert deduce_single_loop(ex1_in) == ex1_p2_exp
    assert solve_part2(ex1_in) == 662985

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
    ex3_p1_exp = [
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
    assert deduce_local(ex3_in) == ex3_p1_exp
    assert solve_part1(ex3_in) == 1853455
    assert deduce_single_loop(ex3_in) == ex3_p2_exp
    assert solve_part2(ex3_in) == 2663193


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day09" / "puzzle_input.txt"
    grid = [line.strip() for line in input_path.read_text().splitlines() if line.strip()]
    print(f"Part 1: {solve_part1(grid)}")
    print(f"Part 2: {solve_part2(grid)}")


if __name__ == "__main__":
    main()
