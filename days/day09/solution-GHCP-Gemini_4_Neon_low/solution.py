from collections import deque
from pathlib import Path

# Directions: 0=N, 1=S, 2=W, 3=E
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
OPP = [1, 0, 3, 2]

TILE_TO_MASK = {
    "|": 0b0011,  # N, S
    "-": 0b1100,  # W, E
    "F": 0b1010,  # S, E
    "7": 0b0110,  # S, W
    "L": 0b1001,  # N, E
    "J": 0b0101,  # N, W
}
MASK_TO_TILE = {v: k for k, v in TILE_TO_MASK.items()}

BASE_TIME = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def propagate(grid: list[str]) -> list[str]:
    rows = len(grid)
    cols = len(grid[0])

    # edge_state[r][c][d]: None (unknown), True (connected), False (disconnected)
    edge = [[[None] * 4 for _ in range(cols)] for _ in range(rows)]
    q = deque()
    in_q = [[False] * cols for _ in range(rows)]

    def enqueue(r: int, c: int) -> None:
        if 0 <= r < rows and 0 <= c < cols and grid[r][c] != "#" and not in_q[r][c]:
            in_q[r][c] = True
            q.append((r, c))

    def set_edge(r: int, c: int, d: int, val: bool) -> bool:
        cur = edge[r][c][d]
        if cur is not None:
            return cur == val
        edge[r][c][d] = val
        enqueue(r, c)
        dr, dc = DIRS[d]
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
            if edge[nr][nc][OPP[d]] is None:
                edge[nr][nc][OPP[d]] = val
                enqueue(nr, nc)
            elif edge[nr][nc][OPP[d]] != val:
                return False
        return True

    # Initialize boundary, obstructions, and known tiles
    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch == "#":
                continue
            for d, (dr, dc) in enumerate(DIRS):
                nr, nc = r + dr, c + dc
                if not (0 <= nr < rows and 0 <= nc < cols) or grid[nr][nc] == "#":
                    if not set_edge(r, c, d, False):
                        raise ValueError("Contradiction at init")
            if ch in TILE_TO_MASK:
                mask = TILE_TO_MASK[ch]
                for d in range(4):
                    if not set_edge(r, c, d, bool(mask & (1 << d))):
                        raise ValueError("Contradiction at known tile")
            enqueue(r, c)

    while q:
        r, c = q.popleft()
        in_q[r][c] = False
        states = edge[r][c]
        trues = sum(1 for s in states if s is True)
        falses = sum(1 for s in states if s is False)
        if trues > 2 or falses > 2:
            raise ValueError(f"Contradiction at ({r}, {c})")
        if trues == 2 and falses < 2:
            for d in range(4):
                if states[d] is None:
                    if not set_edge(r, c, d, False):
                        raise ValueError("Contradiction")
        elif falses == 2 and trues < 2:
            for d in range(4):
                if states[d] is None:
                    if not set_edge(r, c, d, True):
                        raise ValueError("Contradiction")

    out = []
    for r in range(rows):
        row_chars = []
        for c in range(cols):
            ch = grid[r][c]
            if ch == "#":
                row_chars.append("#")
            else:
                states = edge[r][c]
                if all(s is not None for s in states):
                    mask = sum((1 << d) for d in range(4) if states[d])
                    row_chars.append(MASK_TO_TILE[mask])
                else:
                    row_chars.append(".")
        out.append("".join(row_chars))
    return out


def score(grid: list[str]) -> int:
    total = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in BASE_TIME:
                pos_factor = 1 + r + 1000 * c
                total += BASE_TIME[ch] * pos_factor
    return total


def solve_part1(text: str) -> int:
    grid = [line.strip() for line in text.strip().splitlines() if line.strip()]
    deduced = propagate(grid)
    return score(deduced)


def solve_part2(text: str) -> int:
    grid = [line.strip() for line in text.strip().splitlines() if line.strip()]
    rows = len(grid)
    cols = len(grid[0])

    # Map trace cells to integer IDs 0..N-1
    cell_id = [[-1] * cols for _ in range(rows)]
    coords: list[tuple[int, int]] = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "#":
                cell_id[r][c] = len(coords)
                coords.append((r, c))
    n = len(coords)

    # For each cell u, neighbors[u][d] = v or -1
    neighbors = [[-1] * 4 for _ in range(n)]
    for u, (r, c) in enumerate(coords):
        for d, (dr, dc) in enumerate(DIRS):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                neighbors[u][d] = cell_id[nr][nc]

    # edge[u][d]: None, True, False
    edge: list[list[bool | None]] = [[None] * 4 for _ in range(n)]
    # Path tracking for subtour elimination:
    # For an endpoint u of a path of True edges, other_end[u] is the other endpoint,
    # and path_len[u] is the number of vertices in that path.
    other_end = list(range(n))
    path_len = [1] * n
    closed_loops = [0]  # mutable counter

    # Undo trail:
    # ("e", u, d) -> reset edge[u][d] = None
    # ("p", u, old_other, old_len) -> restore other_end[u], path_len[u]
    # ("c",) -> decrement closed_loops[0]
    trail: list[tuple] = []

    def undo(mark: int) -> None:
        while len(trail) > mark:
            item = trail.pop()
            kind = item[0]
            if kind == "e":
                edge[item[1]][item[2]] = None
            elif kind == "p":
                other_end[item[1]] = item[2]
                path_len[item[1]] = item[3]
            else:
                closed_loops[0] -= 1

    def propagate_from(initial_edges: list[tuple[int, int, bool]]) -> bool:
        q = deque()
        in_q: set[int] = set()

        def enq(u: int) -> None:
            if u not in in_q:
                in_q.add(u)
                q.append(u)

        def set_e(u: int, d: int, val: bool) -> bool:
            cur = edge[u][d]
            if cur is not None:
                return cur == val
            edge[u][d] = val
            trail.append(("e", u, d))
            enq(u)
            v = neighbors[u][d]
            if v != -1:
                od = OPP[d]
                cur2 = edge[v][od]
                if cur2 is None:
                    edge[v][od] = val
                    trail.append(("e", v, od))
                    enq(v)
                elif cur2 != val:
                    return False

                if val:
                    # Merge paths of u and v
                    eu = other_end[u]
                    ev = other_end[v]
                    if eu == v:
                        # Closing a loop!
                        if path_len[u] < n:
                            return False
                        closed_loops[0] += 1
                        trail.append(("c",))
                    else:
                        new_len = path_len[u] + path_len[v]
                        trail.append(("p", eu, other_end[eu], path_len[eu]))
                        trail.append(("p", ev, other_end[ev], path_len[ev]))
                        other_end[eu] = ev
                        other_end[ev] = eu
                        path_len[eu] = new_len
                        path_len[ev] = new_len
                        # If eu and ev are adjacent and 2 < new_len < n, forbid edge between them
                        if 2 < new_len < n:
                            for dd in range(4):
                                if neighbors[eu][dd] == ev:
                                    if edge[eu][dd] is True:
                                        return False
                                    if edge[eu][dd] is None:
                                        if not set_e(eu, dd, False):
                                            return False
                                    break
            else:
                if val:
                    return False
            return True

        for u, d, val in initial_edges:
            if not set_e(u, d, val):
                return False

        while q:
            u = q.popleft()
            in_q.remove(u)
            states = edge[u]
            trues = 0
            falses = 0
            for s in states:
                if s is True:
                    trues += 1
                elif s is False:
                    falses += 1
            if trues > 2 or falses > 2:
                return False
            if trues == 2 and falses < 2:
                for d in range(4):
                    if states[d] is None:
                        if not set_e(u, d, False):
                            return False
            elif falses == 2 and trues < 2:
                for d in range(4):
                    if states[d] is None:
                        if not set_e(u, d, True):
                            return False
        return True

    # Initialize boundary, obstructions, and known tiles
    init_edges: list[tuple[int, int, bool]] = []
    for u, (r, c) in enumerate(coords):
        for d in range(4):
            if neighbors[u][d] == -1:
                init_edges.append((u, d, False))
        ch = grid[r][c]
        if ch in TILE_TO_MASK:
            mask = TILE_TO_MASK[ch]
            for d in range(4):
                init_edges.append((u, d, bool(mask & (1 << d))))

    if not propagate_from(init_edges):
        raise ValueError("Unsolvable at init")

    def search() -> bool:
        # Pick an unknown edge: prefer a cell with 2 unknowns (most constrained)
        best_u = -1
        best_d = -1
        best_unk = 5
        for u in range(n):
            states = edge[u]
            unk = 0
            first_d = -1
            for d in range(4):
                if states[d] is None:
                    unk += 1
                    if first_d == -1:
                        first_d = d
            if unk > 0 and unk < best_unk:
                best_unk = unk
                best_u = u
                best_d = first_d
                if best_unk == 2:
                    break

        if best_u == -1:
            return closed_loops[0] == 1

        for val in (True, False):
            mark = len(trail)
            if propagate_from([(best_u, best_d, val)]):
                if search():
                    return True
            undo(mark)
        return False

    if not search():
        raise ValueError("No Hamiltonian cycle found")

    out = [list(row) for row in grid]
    for u, (r, c) in enumerate(coords):
        mask = sum((1 << d) for d in range(4) if edge[u][d])
        out[r][c] = MASK_TO_TILE[mask]
    return score(["".join(row) for row in out])


def test_examples() -> None:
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
""".strip().splitlines()
    res1 = propagate([l.strip() for l in ex1.strip().splitlines()])
    assert res1 == ex1_expected, f"Ex1 mismatch:\n{res1}\nvs\n{ex1_expected}"
    assert score(res1) == 290521, f"Ex1 score: {score(res1)}"
    assert solve_part2(ex1) == 662985, f"Ex1 part2: {solve_part2(ex1)}"

    ex2 = """
F-7
|#|
L-J
"""
    assert solve_part1(ex2) == 50104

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
""".strip().splitlines()
    res3 = propagate([l.strip() for l in ex3.strip().splitlines()])
    assert res3 == ex3_expected
    assert score(res3) == 1853455, f"Ex3 score: {score(res3)}"
    assert solve_part2(ex3) == 2663193, f"Ex3 part2: {solve_part2(ex3)}"
    print("All examples passed!")


if __name__ == "__main__":
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day09" / "puzzle_input.txt"
    text = input_path.read_text()
    print(f"Part 1: {solve_part1(text)}")
    print(f"Part 2: {solve_part2(text)}")
