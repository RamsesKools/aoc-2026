from collections import deque
from pathlib import Path

BASE_TIME = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

# Directions: U=0, D=1, L=2, R=3
U, D, L, R = 0, 1, 2, 3
DIRS = [(-1, 0, U, D), (1, 0, D, U), (0, -1, L, R), (0, 1, R, L)]

SHAPE_DIRS = {
    "|": (U, D),
    "-": (L, R),
    "F": (D, R),
    "7": (D, L),
    "L": (U, R),
    "J": (U, L),
}

DIRS_TO_SHAPE = {frozenset(dirs): shape for shape, dirs in SHAPE_DIRS.items()}


def compute_score(grid: list[list[str]]) -> int:
    H = len(grid)
    W = len(grid[0])
    total = 0
    for r in range(H):
        for c in range(W):
            ch = grid[r][c]
            if ch in BASE_TIME:
                pos_factor = 1 + r + 1000 * c
                total += BASE_TIME[ch] * pos_factor
    return total


def solve_part1(text: str) -> int:
    grid = [list(line) for line in text.strip().splitlines()]
    H = len(grid)
    W = len(grid[0])

    # edge_state[r][c][d]: None = unknown, True = connected, False = not connected
    edge_state = [[[None] * 4 for _ in range(W)] for _ in range(H)]

    q = deque()
    in_q = [[False] * W for _ in range(H)]

    def enqueue(r: int, c: int) -> None:
        if 0 <= r < H and 0 <= c < W and not in_q[r][c]:
            in_q[r][c] = True
            q.append((r, c))

    def set_edge(r: int, c: int, d: int, val: bool) -> None:
        if edge_state[r][c][d] == val:
            return
        assert edge_state[r][c][d] is None
        edge_state[r][c][d] = val
        enqueue(r, c)
        dr, dc, _, opp_d = DIRS[d]
        nr, nc = r + dr, c + dc
        if 0 <= nr < H and 0 <= nc < W:
            if edge_state[nr][nc][opp_d] != val:
                assert edge_state[nr][nc][opp_d] is None
                edge_state[nr][nc][opp_d] = val
                enqueue(nr, nc)

    # Initialize boundary edges and known cells
    for r in range(H):
        for c in range(W):
            if r == 0:
                set_edge(r, c, U, False)
            if r == H - 1:
                set_edge(r, c, D, False)
            if c == 0:
                set_edge(r, c, L, False)
            if c == W - 1:
                set_edge(r, c, R, False)

            ch = grid[r][c]
            if ch == "#":
                for d in range(4):
                    set_edge(r, c, d, False)
            elif ch in SHAPE_DIRS:
                conn = SHAPE_DIRS[ch]
                for d in range(4):
                    set_edge(r, c, d, d in conn)
            else:
                enqueue(r, c)

    while q:
        r, c = q.popleft()
        in_q[r][c] = False
        if grid[r][c] == "#":
            continue

        states = edge_state[r][c]
        true_dirs = [d for d in range(4) if states[d] is True]
        false_dirs = [d for d in range(4) if states[d] is False]
        none_dirs = [d for d in range(4) if states[d] is None]

        if len(true_dirs) == 2:
            for d in none_dirs:
                set_edge(r, c, d, False)
            if grid[r][c] == ".":
                grid[r][c] = DIRS_TO_SHAPE[frozenset(true_dirs)]
        elif len(false_dirs) == 2:
            for d in none_dirs:
                set_edge(r, c, d, True)
            all_true = true_dirs + none_dirs
            if grid[r][c] == ".":
                grid[r][c] = DIRS_TO_SHAPE[frozenset(all_true)]

    return compute_score(grid)


def solve_part2(text: str) -> int:
    orig_grid = [list(line) for line in text.strip().splitlines()]
    H = len(orig_grid)
    W = len(orig_grid[0])
    total_traces = sum(1 for r in range(H) for c in range(W) if orig_grid[r][c] != "#")

    # Represent state for constraint propagation + backtracking
    # For each cell index idx = r * W + c:
    # edge_state[idx][d] in {None, True, False}
    # For chain tracking: endpoint_mate[idx] = the other endpoint of the chain containing idx
    # (for an isolated vertex with 0 True edges, endpoint_mate[idx] = idx; for degree-1, the other end; for degree-2 internal vertex, we don't query it)
    # chain_edges[idx] = number of True edges in the chain whose endpoints are idx and endpoint_mate[idx]

    N = H * W
    is_obs = [orig_grid[r][c] == "#" for r in range(H) for c in range(W)]
    neighbors = [[-1] * 4 for _ in range(N)]
    for r in range(H):
        for c in range(W):
            idx = r * W + c
            for d, (dr, dc, _, _) in enumerate(DIRS):
                nr, nc = r + dr, c + dc
                if 0 <= nr < H and 0 <= nc < W:
                    neighbors[idx][d] = nr * W + nc

    OPP = [D, U, R, L]

    edge_state = [[None] * 4 for _ in range(N)]
    endpoint_mate = list(range(N))
    num_true_edges = [0]  # total True undirected edges so far

    trail = []

    def set_edge(u: int, d: int, val: bool) -> bool:
        cur = edge_state[u][d]
        if cur is not None:
            return cur == val
        v = neighbors[u][d]
        opp_d = OPP[d]
        if v != -1:
            cur_v = edge_state[v][opp_d]
            if cur_v is not None and cur_v != val:
                return False

        # Check degree constraints before setting
        if val:
            if v == -1 or is_obs[u] or is_obs[v]:
                return False
            tu = sum(1 for x in edge_state[u] if x is True)
            tv = sum(1 for x in edge_state[v] if x is True)
            if tu >= 2 or tv >= 2:
                return False
            # Check cycle constraint
            if endpoint_mate[u] == v:
                if num_true_edges[0] + 1 < total_traces:
                    return False
        else:
            if not is_obs[u]:
                fu = sum(1 for x in edge_state[u] if x is False)
                if fu >= 2:
                    return False
            if v != -1 and not is_obs[v]:
                fv = sum(1 for x in edge_state[v] if x is False)
                if fv >= 2:
                    return False

        edge_state[u][d] = val
        if v != -1:
            edge_state[v][opp_d] = val

        old_mate_u = -1
        old_mate_v = -1
        eu = -1
        ev = -1
        if val:
            eu = endpoint_mate[u]
            ev = endpoint_mate[v]
            old_mate_u = endpoint_mate[eu]
            old_mate_v = endpoint_mate[ev]
            endpoint_mate[eu] = ev
            endpoint_mate[ev] = eu
            num_true_edges[0] += 1

        trail.append((u, d, v, opp_d, val, eu, old_mate_u, ev, old_mate_v))
        q.append(u)
        if v != -1:
            q.append(v)
            if val:
                q.append(eu)
                q.append(ev)
        return True

    def undo(target_len: int) -> None:
        while len(trail) > target_len:
            u, d, v, opp_d, val, eu, old_mate_u, ev, old_mate_v = trail.pop()
            edge_state[u][d] = None
            if v != -1:
                edge_state[v][opp_d] = None
            if val:
                endpoint_mate[eu] = old_mate_u
                endpoint_mate[ev] = old_mate_v
                num_true_edges[0] -= 1

    q = deque()

    def propagate() -> bool:
        while q:
            u = q.popleft()
            if is_obs[u]:
                continue
            st = edge_state[u]
            t_cnt = 0
            f_cnt = 0
            for d in range(4):
                if st[d] is True:
                    t_cnt += 1
                elif st[d] is False:
                    f_cnt += 1
            if t_cnt > 2 or f_cnt > 2:
                return False
            if t_cnt == 2 and f_cnt < 2:
                for d in range(4):
                    if st[d] is None:
                        if not set_edge(u, d, False):
                            return False
            elif f_cnt == 2 and t_cnt < 2:
                for d in range(4):
                    if st[d] is None:
                        if not set_edge(u, d, True):
                            return False

            # Check if any None edge would close a premature loop
            st = edge_state[u]
            for d in range(4):
                if st[d] is None:
                    v = neighbors[u][d]
                    if v != -1 and endpoint_mate[u] == v and num_true_edges[0] + 1 < total_traces:
                        if not set_edge(u, d, False):
                            return False
        return True

    # Initialize
    for r in range(H):
        for c in range(W):
            u = r * W + c
            if r == 0:
                assert set_edge(u, U, False)
            if r == H - 1:
                assert set_edge(u, D, False)
            if c == 0:
                assert set_edge(u, L, False)
            if c == W - 1:
                assert set_edge(u, R, False)

            ch = orig_grid[r][c]
            if ch == "#":
                for d in range(4):
                    assert set_edge(u, d, False)
            elif ch in SHAPE_DIRS:
                conn = SHAPE_DIRS[ch]
                for d in range(4):
                    assert set_edge(u, d, d in conn)
            else:
                q.append(u)

    assert propagate()

    def solve() -> bool:
        if num_true_edges[0] == total_traces:
            return True

        # Pick an undecided edge, preferring cells with degree 1 (chain endpoints) or fewer None edges
        best_u = -1
        best_d = -1
        best_prio = 99
        for u in range(N):
            if is_obs[u]:
                continue
            st = edge_state[u]
            none_dirs = [d for d in range(4) if st[d] is None]
            if not none_dirs:
                continue
            t_cnt = sum(1 for d in range(4) if st[d] is True)
            prio = (0 if t_cnt == 1 else 1) * 10 + len(none_dirs)
            if prio < best_prio:
                best_prio = prio
                best_u = u
                best_d = none_dirs[0]
                if best_prio == 2:
                    break

        if best_u == -1:
            return num_true_edges[0] == total_traces

        for val in (True, False):
            mark = len(trail)
            q.clear()
            if set_edge(best_u, best_d, val) and propagate():
                if solve():
                    return True
            undo(mark)
        return False

    assert solve()

    res_grid = [row[:] for row in orig_grid]
    for r in range(H):
        for c in range(W):
            u = r * W + c
            if not is_obs[u]:
                true_dirs = [d for d in range(4) if edge_state[u][d] is True]
                assert len(true_dirs) == 2
                res_grid[r][c] = DIRS_TO_SHAPE[frozenset(true_dirs)]

    return compute_score(res_grid)


def main() -> None:
    ex1 = """...#..
......
F...F.
L..7..
......
...#.."""
    assert solve_part1(ex1) == 290521
    assert solve_part2(ex1) == 662985

    ex2 = """F-7
|#|
L-J"""
    assert solve_part1(ex2) == 50104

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
    assert solve_part1(ex3) == 1853455
    assert solve_part2(ex3) == 2663193

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day09" / "puzzle_input.txt"
    puzzle_input = input_path.read_text()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")


if __name__ == "__main__":
    main()
