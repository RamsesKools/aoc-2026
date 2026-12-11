from pathlib import Path

# Directions: N=(-1,0), S=(1,0), W=(0,-1), E=(0,1)
DIRS = {
    'N': (-1, 0),
    'S': (1, 0),
    'W': (0, -1),
    'E': (0, 1),
}
OPP = {'N': 'S', 'S': 'N', 'W': 'E', 'E': 'W'}

SHAPES = {
    '|': frozenset({'N', 'S'}),
    '-': frozenset({'W', 'E'}),
    'F': frozenset({'S', 'E'}),
    '7': frozenset({'S', 'W'}),
    'L': frozenset({'N', 'E'}),
    'J': frozenset({'N', 'W'}),
}

BASE_TIME = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}

ALL_SHAPES = frozenset(SHAPES.keys())


def deduce(grid: list[str]) -> list[list[str]]:
    R = len(grid)
    C = len(grid[0])

    poss: list[list[set[str]]] = []
    for r in range(R):
        row = []
        for c in range(C):
            ch = grid[r][c]
            if ch == '#':
                row.append(set())
            elif ch == '.':
                row.append(set(ALL_SHAPES))
            else:
                row.append({ch})
        poss.append(row)

    changed = True
    while changed:
        changed = False
        for r in range(R):
            for c in range(C):
                if grid[r][c] == '#' or len(poss[r][c]) <= 1:
                    continue
                for d, (dr, dc) in DIRS.items():
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < R and 0 <= nc < C) or grid[nr][nc] == '#':
                        to_remove = {s for s in poss[r][c] if d in SHAPES[s]}
                        if to_remove:
                            poss[r][c] -= to_remove
                            changed = True
                    else:
                        od = OPP[d]
                        n_poss = poss[nr][nc]
                        can_connect = any(od in SHAPES[s] for s in n_poss)
                        must_connect = all(od in SHAPES[s] for s in n_poss)
                        if not can_connect:
                            to_remove = {s for s in poss[r][c] if d in SHAPES[s]}
                            if to_remove:
                                poss[r][c] -= to_remove
                                changed = True
                        elif must_connect:
                            to_remove = {s for s in poss[r][c] if d not in SHAPES[s]}
                            if to_remove:
                                poss[r][c] -= to_remove
                                changed = True

    out = []
    for r in range(R):
        row = []
        for c in range(C):
            if grid[r][c] == '#':
                row.append('#')
            elif len(poss[r][c]) == 1:
                row.append(next(iter(poss[r][c])))
            else:
                row.append('.')
        out.append(row)
    return out


def print_time(board: list[list[str]]) -> int:
    total = 0
    for r, row in enumerate(board):
        for c, ch in enumerate(row):
            if ch in BASE_TIME:
                factor = 1 + r + 1000 * c
                total += BASE_TIME[ch] * factor
    return total


def solve_part1(text: str) -> int:
    grid = [line.strip() for line in text.strip().splitlines() if line.strip()]
    board = deduce(grid)
    return print_time(board)


def solve_part2(text: str) -> int:
    grid = [line.strip() for line in text.strip().splitlines() if line.strip()]
    R = len(grid)
    C = len(grid[0])

    cell_id = [[-1] * C for _ in range(R)]
    cells = []
    for r in range(R):
        for c in range(C):
            if grid[r][c] != '#':
                cell_id[r][c] = len(cells)
                cells.append((r, c))
    N = len(cells)

    SHAPE_LIST = ['|', '-', 'F', '7', 'L', 'J']
    SHAPE_IDX = {s: i for i, s in enumerate(SHAPE_LIST)}
    DIR_MASK = {}
    for d in DIRS:
        m = 0
        for i, s in enumerate(SHAPE_LIST):
            if d in SHAPES[s]:
                m |= (1 << i)
        DIR_MASK[d] = m

    poss = [0] * N
    for idx, (r, c) in enumerate(cells):
        ch = grid[r][c]
        if ch == '.':
            poss[idx] = 0b111111
        else:
            poss[idx] = 1 << SHAPE_IDX[ch]

    neigh = [[] for _ in range(N)]
    for idx, (r, c) in enumerate(cells):
        for d, (dr, dc) in DIRS.items():
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and cell_id[nr][nc] != -1:
                neigh[idx].append((d, cell_id[nr][nc], OPP[d]))
            else:
                poss[idx] &= ~DIR_MASK[d]

    def propagate(p: list[int]) -> list[int] | None:
        p = p[:]
        q = list(range(N))
        in_q = [True] * N
        head = 0
        while head < len(q):
            u = q[head]
            head += 1
            in_q[u] = False
            pu = p[u]
            if pu == 0:
                return None
            for d, v, od in neigh[u]:
                pv = p[v]
                if pv == 0:
                    return None
                d_mask = DIR_MASK[d]
                od_mask = DIR_MASK[od]
                can_v = (pv & od_mask) != 0
                must_v = (pv & ~od_mask) == 0
                new_pu = pu
                if not can_v:
                    new_pu &= ~d_mask
                elif must_v:
                    new_pu &= d_mask
                if new_pu != pu:
                    if new_pu == 0:
                        return None
                    p[u] = new_pu
                    pu = new_pu
                    for _, w, _ in neigh[u]:
                        if not in_q[w]:
                            q.append(w)
                            in_q[w] = True
        return p

    def check_no_subtour(p: list[int]) -> bool:
        parent = list(range(N))
        size = [1] * N

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for u in range(N):
            pu = p[u]
            for d, v, od in neigh[u]:
                if d in ('E', 'S'):
                    if (pu & ~DIR_MASK[d]) == 0:
                        ru, rv = find(u), find(v)
                        if ru == rv:
                            if size[ru] < N:
                                return False
                        else:
                            if size[ru] < size[rv]:
                                ru, rv = rv, ru
                            parent[rv] = ru
                            size[ru] += size[rv]
        return True

    def backtrack(p: list[int]) -> list[int] | None:
        p = propagate(p)
        if p is None:
            return None
        if not check_no_subtour(p):
            return None

        best_u = -1
        best_cnt = 10
        for u in range(N):
            cnt = p[u].bit_count()
            if cnt > 1 and cnt < best_cnt:
                best_cnt = cnt
                best_u = u
                if cnt == 2:
                    break

        if best_u == -1:
            return p

        pu = p[best_u]
        for i in range(6):
            if pu & (1 << i):
                np = p[:]
                np[best_u] = 1 << i
                res = backtrack(np)
                if res is not None:
                    return res
        return None

    res = backtrack(poss)
    assert res is not None, "No solution found!"
    board = [['#'] * C for _ in range(R)]
    for idx, (r, c) in enumerate(cells):
        s_idx = (res[idx] & -res[idx]).bit_length() - 1
        board[r][c] = SHAPE_LIST[s_idx]
    return print_time(board)


def test_examples() -> None:
    ex1 = """
...#..
......
F...F.
L..7..
......
...#..
"""
    assert solve_part1(ex1) == 290521
    assert solve_part2(ex1) == 662985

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
    assert solve_part1(ex3) == 1853455
    assert solve_part2(ex3) == 2663193
    print("All examples passed!")


if __name__ == "__main__":
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day09" / "puzzle_input.txt"
    if input_path.exists():
        text = input_path.read_text()
        print(f"Part 1: {solve_part1(text)}")
        print(f"Part 2: {solve_part2(text)}")
