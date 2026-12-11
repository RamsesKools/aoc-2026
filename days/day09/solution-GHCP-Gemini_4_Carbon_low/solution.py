from collections import deque
from pathlib import Path

SHAPES: dict[str, tuple[int, int, int, int]] = {
    "|": (1, 1, 0, 0),  # (U, D, L, R)
    "-": (0, 0, 1, 1),
    "F": (0, 1, 0, 1),
    "7": (0, 1, 1, 0),
    "L": (1, 0, 0, 1),
    "J": (1, 0, 1, 0),
}
INV_SHAPES: dict[tuple[int, int, int, int], str] = {v: k for k, v in SHAPES.items()}
PRINT_COSTS: dict[str, int] = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}


def deduce_local(text: str) -> tuple[list[str], int]:
    grid = [list(line) for line in text.strip().splitlines()]
    rows = len(grid)
    cols = len(grid[0])

    # h_edges[r][c]: horizontal connection between (r, c - 1) and (r, c)
    # v_edges[r][c]: vertical connection between (r - 1, c) and (r, c)
    h_edges: list[list[int | None]] = [[None] * (cols + 1) for _ in range(rows)]
    v_edges: list[list[int | None]] = [[None] * cols for _ in range(rows + 1)]

    in_queue = [[False] * cols for _ in range(rows)]
    queue: deque[tuple[int, int]] = deque()

    def enqueue(r: int, c: int) -> None:
        if 0 <= r < rows and 0 <= c < cols and grid[r][c] != "#" and not in_queue[r][c]:
            in_queue[r][c] = True
            queue.append((r, c))

    def set_h(r: int, c: int, val: int) -> None:
        cur = h_edges[r][c]
        if cur is not None:
            if cur != val:
                raise ValueError(f"Contradiction on h_edge {(r, c)}")
            return
        h_edges[r][c] = val
        enqueue(r, c - 1)
        enqueue(r, c)

    def set_v(r: int, c: int, val: int) -> None:
        cur = v_edges[r][c]
        if cur is not None:
            if cur != val:
                raise ValueError(f"Contradiction on v_edge {(r, c)}")
            return
        v_edges[r][c] = val
        enqueue(r - 1, c)
        enqueue(r, c)

    for r in range(rows):
        set_h(r, 0, 0)
        set_h(r, cols, 0)
    for c in range(cols):
        set_v(0, c, 0)
        set_v(rows, c, 0)

    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch == "#":
                set_v(r, c, 0)
                set_v(r + 1, c, 0)
                set_h(r, c, 0)
                set_h(r, c + 1, 0)
            elif ch in SHAPES:
                u, d, left, right = SHAPES[ch]
                set_v(r, c, u)
                set_v(r + 1, c, d)
                set_h(r, c, left)
                set_h(r, c + 1, right)

    while queue:
        r, c = queue.popleft()
        in_queue[r][c] = False
        u = v_edges[r][c]
        d = v_edges[r + 1][c]
        left = h_edges[r][c]
        right = h_edges[r][c + 1]
        edges = (u, d, left, right)
        ones = edges.count(1)
        zeros = edges.count(0)
        if ones > 2 or zeros > 2:
            raise ValueError(f"Invalid degree at {(r, c)}: {edges}")
        if ones == 2 and zeros < 2:
            if u is None:
                set_v(r, c, 0)
            if d is None:
                set_v(r + 1, c, 0)
            if left is None:
                set_h(r, c, 0)
            if right is None:
                set_h(r, c + 1, 0)
        elif zeros == 2 and ones < 2:
            if u is None:
                set_v(r, c, 1)
            if d is None:
                set_v(r + 1, c, 1)
            if left is None:
                set_h(r, c, 1)
            if right is None:
                set_h(r, c + 1, 1)

    result_board: list[str] = []
    total_time = 0
    for r in range(rows):
        row_chars: list[str] = []
        for c in range(cols):
            if grid[r][c] == "#":
                row_chars.append("#")
                continue
            edges = (v_edges[r][c], v_edges[r + 1][c], h_edges[r][c], h_edges[r][c + 1])
            if None not in edges:
                shape = INV_SHAPES[edges]  # type: ignore[index]
                row_chars.append(shape)
                pos_factor = 1 + r + 1000 * c
                total_time += PRINT_COSTS[shape] * pos_factor
            else:
                row_chars.append(".")
        result_board.append("".join(row_chars))

    return result_board, total_time


def solve_part1(text: str) -> int:
    _, total_time = deduce_local(text)
    return total_time


def _tarjan_scc(adj: list[list[list[int]]]) -> list[int]:
    n = len(adj)
    index = 0
    indices = [-1] * n
    lowlink = [-1] * n
    on_stack = [False] * n
    stack: list[int] = []
    scc_id = [-1] * n
    scc_cnt = 0

    # Iterative Tarjan to avoid recursion limit issues
    for start in range(n):
        if indices[start] != -1:
            continue
        call_stack: list[tuple[int, int]] = [(start, 0)]
        indices[start] = lowlink[start] = index
        index += 1
        stack.append(start)
        on_stack[start] = True

        while call_stack:
            u, edge_idx = call_stack[-1]
            if edge_idx < len(adj[u]):
                call_stack[-1] = (u, edge_idx + 1)
                to, cap, _ = adj[u][edge_idx]
                if cap > 0:
                    if indices[to] == -1:
                        indices[to] = lowlink[to] = index
                        index += 1
                        stack.append(to)
                        on_stack[to] = True
                        call_stack.append((to, 0))
                    elif on_stack[to]:
                        if indices[to] < lowlink[u]:
                            lowlink[u] = indices[to]
            else:
                call_stack.pop()
                if call_stack:
                    parent = call_stack[-1][0]
                    if lowlink[u] < lowlink[parent]:
                        lowlink[parent] = lowlink[u]
                if lowlink[u] == indices[u]:
                    while True:
                        w = stack.pop()
                        on_stack[w] = False
                        scc_id[w] = scc_cnt
                        if w == u:
                            break
                    scc_cnt += 1

    return scc_id


def _verify_single_loop(
    orig_grid: list[list[str]], board: list[str]
) -> None:
    rows = len(orig_grid)
    cols = len(orig_grid[0])
    total_traces = 0
    start: tuple[int, int] | None = None

    for r in range(rows):
        for c in range(cols):
            orig = orig_grid[r][c]
            cur = board[r][c]
            if orig == "#":
                assert cur == "#"
                continue
            assert cur in SHAPES
            if orig != ".":
                assert cur == orig
            total_traces += 1
            if start is None:
                start = (r, c)

    assert start is not None
    visited: set[tuple[int, int]] = set()
    prev: tuple[int, int] | None = None
    curr = start

    while True:
        visited.add(curr)
        r, c = curr
        u, d, left, right = SHAPES[board[r][c]]
        neighbors: list[tuple[int, int]] = []
        if u:
            assert r > 0 and SHAPES[board[r - 1][c]][1] == 1
            neighbors.append((r - 1, c))
        if d:
            assert r + 1 < rows and SHAPES[board[r + 1][c]][0] == 1
            neighbors.append((r + 1, c))
        if left:
            assert c > 0 and SHAPES[board[r][c - 1]][3] == 1
            neighbors.append((r, c - 1))
        if right:
            assert c + 1 < cols and SHAPES[board[r][c + 1]][2] == 1
            neighbors.append((r, c + 1))

        assert len(neighbors) == 2
        nxt = neighbors[0] if neighbors[0] != prev else neighbors[1]
        prev, curr = curr, nxt
        if curr == start:
            break

    assert len(visited) == total_traces


def deduce_full_loop(text: str) -> tuple[list[str], int]:
    grid = [list(line) for line in text.strip().splitlines()]
    rows = len(grid)
    cols = len(grid[0])
    n_cells = rows * cols
    total_traces = sum(ch != "#" for row in grid for ch in row)

    h_edges: list[list[int | None]] = [[None] * (cols + 1) for _ in range(rows)]
    v_edges: list[list[int | None]] = [[None] * cols for _ in range(rows + 1)]

    other_end = list(range(n_cells))
    path_edges = [0] * n_cells
    added_ones: set[tuple[int, int]] = set()

    def record_one_edge(u: int, w: int) -> None:
        key = (u, w) if u < w else (w, u)
        if key in added_ones:
            return
        added_ones.add(key)
        eu, ew = other_end[u], other_end[w]
        if eu == w:
            if path_edges[u] + 1 != total_traces:
                raise ValueError("Premature closed loop")
            return
        new_len = path_edges[eu] + path_edges[ew] + 1
        other_end[eu] = ew
        other_end[ew] = eu
        path_edges[eu] = new_len
        path_edges[ew] = new_len

    for r in range(rows):
        h_edges[r][0] = 0
        h_edges[r][cols] = 0
    for c in range(cols):
        v_edges[0][c] = 0
        v_edges[rows][c] = 0

    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch == "#":
                v_edges[r][c] = 0
                v_edges[r + 1][c] = 0
                h_edges[r][c] = 0
                h_edges[r][c + 1] = 0
            elif ch in SHAPES:
                u, d, left, right = SHAPES[ch]
                v_edges[r][c] = u
                v_edges[r + 1][c] = d
                h_edges[r][c] = left
                h_edges[r][c + 1] = right

    for r in range(rows):
        for c in range(1, cols):
            if h_edges[r][c] == 1:
                record_one_edge(r * cols + c - 1, r * cols + c)
    for r in range(1, rows):
        for c in range(cols):
            if v_edges[r][c] == 1:
                record_one_edge((r - 1) * cols + c, r * cols + c)

    while True:
        local_changed = True
        while local_changed:
            local_changed = False
            for r in range(rows):
                for c in range(cols):
                    if grid[r][c] == "#":
                        continue
                    es = (
                        v_edges[r][c],
                        v_edges[r + 1][c],
                        h_edges[r][c],
                        h_edges[r][c + 1],
                    )
                    ones = es.count(1)
                    zeros = es.count(0)
                    if ones > 2 or zeros > 2:
                        raise ValueError(f"Invalid degree at {(r, c)}: {es}")
                    if ones == 2 and zeros < 2:
                        if v_edges[r][c] is None:
                            v_edges[r][c] = 0
                            local_changed = True
                        if v_edges[r + 1][c] is None:
                            v_edges[r + 1][c] = 0
                            local_changed = True
                        if h_edges[r][c] is None:
                            h_edges[r][c] = 0
                            local_changed = True
                        if h_edges[r][c + 1] is None:
                            h_edges[r][c + 1] = 0
                            local_changed = True
                    elif zeros == 2 and ones < 2:
                        if v_edges[r][c] is None:
                            v_edges[r][c] = 1
                            record_one_edge((r - 1) * cols + c, r * cols + c)
                            local_changed = True
                        if v_edges[r + 1][c] is None:
                            v_edges[r + 1][c] = 1
                            record_one_edge(r * cols + c, (r + 1) * cols + c)
                            local_changed = True
                        if h_edges[r][c] is None:
                            h_edges[r][c] = 1
                            record_one_edge(r * cols + c - 1, r * cols + c)
                            local_changed = True
                        if h_edges[r][c + 1] is None:
                            h_edges[r][c + 1] = 1
                            record_one_edge(r * cols + c, r * cols + c + 1)
                            local_changed = True

            for r in range(rows):
                for c in range(1, cols):
                    if h_edges[r][c] is None:
                        u, w = r * cols + c - 1, r * cols + c
                        if other_end[u] == w and path_edges[u] + 1 < total_traces:
                            h_edges[r][c] = 0
                            local_changed = True
            for r in range(1, rows):
                for c in range(cols):
                    if v_edges[r][c] is None:
                        u, w = (r - 1) * cols + c, r * cols + c
                        if other_end[u] == w and path_edges[u] + 1 < total_traces:
                            v_edges[r][c] = 0
                            local_changed = True

        # Global bipartite 2-factor deduction via max-flow + residual SCCs
        src = n_cells
        sink = n_cells + 1
        num_nodes = n_cells + 2
        adj: list[list[list[int]]] = [[] for _ in range(num_nodes)]

        def add_flow_edge(a: int, b: int, cap: int) -> tuple[int, int]:
            adj[a].append([b, cap, len(adj[b])])
            adj[b].append([a, 0, len(adj[a]) - 1])
            return a, len(adj[a]) - 1

        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == "#":
                    continue
                rem = 2 - (
                    v_edges[r][c],
                    v_edges[r + 1][c],
                    h_edges[r][c],
                    h_edges[r][c + 1],
                ).count(1)
                if rem > 0:
                    u = r * cols + c
                    if (r + c) % 2 == 0:
                        add_flow_edge(src, u, rem)
                    else:
                        add_flow_edge(u, sink, rem)

        unk_edges: list[tuple[str, int, int, int, int, tuple[int, int]]] = []
        for r in range(rows):
            for c in range(1, cols):
                if h_edges[r][c] is None:
                    u, w = r * cols + c - 1, r * cols + c
                    a, b = (u, w) if (r + c - 1) % 2 == 0 else (w, u)
                    unk_edges.append(("h", r, c, u, w, add_flow_edge(a, b, 1)))
        for r in range(1, rows):
            for c in range(cols):
                if v_edges[r][c] is None:
                    u, w = (r - 1) * cols + c, r * cols + c
                    a, b = (u, w) if (r - 1 + c) % 2 == 0 else (w, u)
                    unk_edges.append(("v", r, c, u, w, add_flow_edge(a, b, 1)))

        if not unk_edges:
            break

        while True:
            level = [-1] * num_nodes
            level[src] = 0
            q = deque([src])
            while q:
                u = q.popleft()
                for to, cap, _ in adj[u]:
                    if cap > 0 and level[to] < 0:
                        level[to] = level[u] + 1
                        q.append(to)
            if level[sink] < 0:
                break
            it = [0] * num_nodes

            def dfs_flow(u: int, pushed: int) -> int:
                if pushed == 0 or u == sink:
                    return pushed
                while it[u] < len(adj[u]):
                    idx = it[u]
                    to, cap, rev = adj[u][idx]
                    if cap > 0 and level[to] == level[u] + 1:
                        tr = dfs_flow(to, pushed if pushed < cap else cap)
                        if tr > 0:
                            adj[u][idx][1] -= tr
                            adj[to][rev][1] += tr
                            return tr
                    it[u] += 1
                return 0

            while dfs_flow(src, 10**9) > 0:
                pass

        scc_id = _tarjan_scc(adj)
        forced = 0
        for kind, r, c, u_orig, w_orig, (a, idx) in unk_edges:
            to, cap, _ = adj[a][idx]
            if scc_id[a] != scc_id[to]:
                val = 1 - cap
                if kind == "h":
                    h_edges[r][c] = val
                else:
                    v_edges[r][c] = val
                if val == 1:
                    record_one_edge(u_orig, w_orig)
                forced += 1

        if forced == 0:
            raise RuntimeError("Board could not be uniquely resolved without branching")

    result_board: list[str] = []
    total_time = 0
    for r in range(rows):
        row_chars: list[str] = []
        for c in range(cols):
            if grid[r][c] == "#":
                row_chars.append("#")
                continue
            edges = (v_edges[r][c], v_edges[r + 1][c], h_edges[r][c], h_edges[r][c + 1])
            assert None not in edges
            shape = INV_SHAPES[edges]  # type: ignore[index]
            row_chars.append(shape)
            total_time += PRINT_COSTS[shape] * (1 + r + 1000 * c)
        result_board.append("".join(row_chars))

    _verify_single_loop(grid, result_board)
    return result_board, total_time


def solve_part2(text: str) -> int:
    _, total_time = deduce_full_loop(text)
    return total_time


def _run_tests() -> None:
    ex1 = """\
...#..
......
F...F.
L..7..
......
...#.."""
    ex1_expected = """\
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ"""
    board1, score1 = deduce_local(ex1)
    assert "\n".join(board1) == ex1_expected
    assert score1 == 290521

    ex1_p2_expected = """\
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ"""
    board1_p2, score1_p2 = deduce_full_loop(ex1)
    assert "\n".join(board1_p2) == ex1_p2_expected
    assert score1_p2 == 662985

    ex2 = """\
F-7
|#|
L-J"""
    _, score2 = deduce_local(ex2)
    assert score2 == 50104
    assert solve_part2(ex2) == 50104

    ex3 = """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""
    ex3_expected = """\
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J"""
    board3, score3 = deduce_local(ex3)
    assert "\n".join(board3) == ex3_expected
    assert score3 == 1853455

    ex3_p2_expected = """\
F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J"""
    board3_p2, score3_p2 = deduce_full_loop(ex3)
    assert "\n".join(board3_p2) == ex3_p2_expected
    assert score3_p2 == 2663193


def main() -> None:
    _run_tests()
    repo_root = Path(__file__).resolve().parents[3]
    puzzle_input = (repo_root / "inputs" / "day09" / "puzzle_input.txt").read_text()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")


if __name__ == "__main__":
    main()
