from pathlib import Path
import sys

sys.setrecursionlimit(100000)

BASE_TIME = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}

# Directions: 0=N, 1=E, 2=S, 3=W
DIRS = [(-1, 0), (0, 1), (1, 0), (0, -1)]
OPP = [2, 3, 0, 1]

TILE_TO_MASK = {
    '|': (1, 0, 1, 0),
    '-': (0, 1, 0, 1),
    'F': (0, 1, 1, 0),
    '7': (0, 0, 1, 1),
    'L': (1, 1, 0, 0),
    'J': (1, 0, 0, 1),
}
MASK_TO_TILE = {v: k for k, v in TILE_TO_MASK.items()}


def propagate_part1(grid: list[str]) -> list[str]:
    H = len(grid)
    W = len(grid[0])
    edges = [[[None] * 4 for _ in range(W)] for _ in range(H)]

    def set_edge(r: int, c: int, d: int, val: int) -> bool:
        cur = edges[r][c][d]
        if cur is not None:
            assert cur == val
            return False
        edges[r][c][d] = val
        nr, nc = r + DIRS[d][0], c + DIRS[d][1]
        if 0 <= nr < H and 0 <= nc < W:
            od = OPP[d]
            if edges[nr][nc][od] is None:
                edges[nr][nc][od] = val
            else:
                assert edges[nr][nc][od] == val
        return True

    for r in range(H):
        for c in range(W):
            ch = grid[r][c]
            if ch == '#':
                for d in range(4):
                    set_edge(r, c, d, 0)
            else:
                if r == 0:
                    set_edge(r, c, 0, 0)
                if r == H - 1:
                    set_edge(r, c, 2, 0)
                if c == 0:
                    set_edge(r, c, 3, 0)
                if c == W - 1:
                    set_edge(r, c, 1, 0)
                if ch in TILE_TO_MASK:
                    mask = TILE_TO_MASK[ch]
                    for d in range(4):
                        set_edge(r, c, d, mask[d])

    changed = True
    while changed:
        changed = False
        for r in range(H):
            for c in range(W):
                if grid[r][c] == '#':
                    continue
                e = edges[r][c]
                ones = sum(1 for x in e if x == 1)
                zeros = sum(1 for x in e if x == 0)
                if ones + zeros == 4:
                    assert ones == 2
                    continue
                if ones == 2:
                    for d in range(4):
                        if e[d] is None:
                            if set_edge(r, c, d, 0):
                                changed = True
                elif zeros == 2:
                    for d in range(4):
                        if e[d] is None:
                            if set_edge(r, c, d, 1):
                                changed = True

    res = []
    for r in range(H):
        row = []
        for c in range(W):
            if grid[r][c] == '#':
                row.append('#')
            else:
                e = tuple(edges[r][c])
                row.append(MASK_TO_TILE[e] if None not in e else '.')
        res.append(''.join(row))
    return res


def solve_part2(grid: list[str]) -> list[str]:
    H = len(grid)
    W = len(grid[0])
    N = H * W
    is_obst = [False] * N
    total_traces = 0
    for r in range(H):
        for c in range(W):
            if grid[r][c] == '#':
                is_obst[r * W + c] = True
            else:
                total_traces += 1

    # Edge representation: flat array of size N * 4, values: -1 (unk), 0, 1
    edges = [-1] * (N * 4)
    ones = [0] * N
    zeros = [0] * N
    # Endpoint tracking for chains of 1-edges:
    # For an endpoint u of a chain, other_end[u] = v, chain_len[u] = number of nodes in chain
    other_end = list(range(N))
    chain_len = [1] * N

    # Trail for backtracking
    edge_trail: list[tuple[int, int]] = []  # (idx, prev_val)
    chain_trail: list[tuple[int, int, int]] = []  # (u, prev_other, prev_len)
    queue: list[int] = []

    def set_edge_raw(u: int, d: int, val: int) -> bool:
        idx = u * 4 + d
        cur = edges[idx]
        if cur != -1:
            return cur == val
        edges[idx] = val
        edge_trail.append((idx, -1))
        if val == 1:
            ones[u] += 1
            if ones[u] > 2:
                return False
        else:
            zeros[u] += 1
            if zeros[u] > 2 and not is_obst[u]:
                return False
        queue.append(u)

        r, c = divmod(u, W)
        dr, dc = DIRS[d]
        nr, nc = r + dr, c + dc
        if 0 <= nr < H and 0 <= nc < W:
            v = nr * W + nc
            od = OPP[d]
            oidx = v * 4 + od
            ocur = edges[oidx]
            if ocur != -1:
                if ocur != val:
                    return False
            else:
                edges[oidx] = val
                edge_trail.append((oidx, -1))
                if val == 1:
                    ones[v] += 1
                    if ones[v] > 2:
                        return False
                else:
                    zeros[v] += 1
                    if zeros[v] > 2 and not is_obst[v]:
                        return False
                queue.append(v)

            if val == 1:
                # Merge chains of u and v
                eu = other_end[u]
                ev = other_end[v]
                if eu == v:
                    # Closing a loop! Allowed only if length == total_traces
                    if chain_len[u] < total_traces:
                        return False
                else:
                    new_len = chain_len[u] + chain_len[v]
                    chain_trail.append((eu, other_end[eu], chain_len[eu]))
                    chain_trail.append((ev, other_end[ev], chain_len[ev]))
                    other_end[eu] = ev
                    other_end[ev] = eu
                    chain_len[eu] = new_len
                    chain_len[ev] = new_len

                    # If eu and ev are adjacent and new_len < total_traces, forbid edge between them
                    if 3 <= new_len < total_traces:
                        er1, ec1 = divmod(eu, W)
                        er2, ec2 = divmod(ev, W)
                        if abs(er1 - er2) + abs(ec1 - ec2) == 1:
                            if er2 == er1 - 1:
                                fd = 0
                            elif ec2 == ec1 + 1:
                                fd = 1
                            elif er2 == er1 + 1:
                                fd = 2
                            else:
                                fd = 3
                            if edges[eu * 4 + fd] == -1:
                                if not set_edge_raw(eu, fd, 0):
                                    return False
                            elif edges[eu * 4 + fd] == 1:
                                return False
        return True

    def propagate() -> bool:
        while queue:
            u = queue.pop()
            if is_obst[u]:
                continue
            o = ones[u]
            z = zeros[u]
            if o > 2 or z > 2:
                return False
            if o + z == 4:
                continue
            if o == 2:
                base = u * 4
                for d in range(4):
                    if edges[base + d] == -1:
                        if not set_edge_raw(u, d, 0):
                            return False
            elif z == 2:
                base = u * 4
                for d in range(4):
                    if edges[base + d] == -1:
                        if not set_edge_raw(u, d, 1):
                            return False
        return True

    def undo(et_mark: int, ct_mark: int) -> None:
        while len(edge_trail) > et_mark:
            idx, prev = edge_trail.pop()
            old = edges[idx]
            edges[idx] = prev
            u = idx >> 2
            if old == 1:
                ones[u] -= 1
            elif old == 0:
                zeros[u] -= 1
        while len(chain_trail) > ct_mark:
            u, po, pl = chain_trail.pop()
            other_end[u] = po
            chain_len[u] = pl
        queue.clear()

    # Initialize
    for r in range(H):
        for c in range(W):
            u = r * W + c
            ch = grid[r][c]
            if ch == '#':
                for d in range(4):
                    assert set_edge_raw(u, d, 0)
            else:
                if r == 0:
                    assert set_edge_raw(u, 0, 0)
                if r == H - 1:
                    assert set_edge_raw(u, 2, 0)
                if c == 0:
                    assert set_edge_raw(u, 3, 0)
                if c == W - 1:
                    assert set_edge_raw(u, 1, 0)
                if ch in TILE_TO_MASK:
                    for d, v in enumerate(TILE_TO_MASK[ch]):
                        assert set_edge_raw(u, d, v)

    assert propagate(), "Initial propagation failed!"

    def pick_branch() -> tuple[int, int] | None:
        # Prefer a cell with 2 unknowns (ones==1, zeros==1)
        best = None
        for u in range(N):
            if is_obst[u]:
                continue
            unk = 4 - ones[u] - zeros[u]
            if unk == 0:
                continue
            if unk == 2:
                base = u * 4
                for d in range(4):
                    if edges[base + d] == -1:
                        return (u, d)
            if best is None:
                base = u * 4
                for d in range(4):
                    if edges[base + d] == -1:
                        best = (u, d)
                        break
        return best

    def dfs() -> bool:
        b = pick_branch()
        if b is None:
            return True
        u, d = b
        for val in (1, 0):
            et_mark = len(edge_trail)
            ct_mark = len(chain_trail)
            if set_edge_raw(u, d, val) and propagate():
                if dfs():
                    return True
            undo(et_mark, ct_mark)
        return False

    assert dfs(), "No solution found!"

    # Build result grid and verify single loop
    res = []
    for r in range(H):
        row = []
        for c in range(W):
            u = r * W + c
            if is_obst[u]:
                row.append('#')
            else:
                mask = tuple(edges[u * 4 + d] for d in range(4))
                row.append(MASK_TO_TILE[mask])
        res.append(''.join(row))

    # Verify single loop
    start = next(u for u in range(N) if not is_obst[u])
    visited = set()
    cur = start
    prev = -1
    while True:
        visited.add(cur)
        r, c = divmod(cur, W)
        nxt = -1
        for d in range(4):
            if edges[cur * 4 + d] == 1:
                nr, nc = r + DIRS[d][0], c + DIRS[d][1]
                v = nr * W + nc
                if v != prev:
                    nxt = v
                    break
        assert nxt != -1
        if nxt == start:
            break
        assert nxt not in visited
        prev, cur = cur, nxt
    assert len(visited) == total_traces, f"Loop len {len(visited)} != {total_traces}"
    return res


def score(grid: list[str]) -> int:
    total = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in BASE_TIME:
                pos_factor = 1 + r + 1000 * c
                total += BASE_TIME[ch] * pos_factor
    return total


def test_examples():
    ex1 = [
        "...#..",
        "......",
        "F...F.",
        "L..7..",
        "......",
        "...#..",
    ]
    ex1_p1 = propagate_part1(ex1)
    assert score(ex1_p1) == 290521
    ex1_p2 = solve_part2(ex1)
    assert score(ex1_p2) == 662985, f"Ex1 p2 score: {score(ex1_p2)}"

    ex2 = [
        "F-7",
        "|#|",
        "L-J",
    ]
    assert score(propagate_part1(ex2)) == 50104

    ex3 = [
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
    ex3_p1 = propagate_part1(ex3)
    assert score(ex3_p1) == 1853455
    ex3_p2 = solve_part2(ex3)
    assert score(ex3_p2) == 2663193, f"Ex3 p2 score: {score(ex3_p2)}"
    print("All examples passed!")


def main():
    test_examples()
    inp = Path("inputs/day09/puzzle_input.txt").read_text().strip().splitlines()
    res1 = propagate_part1(inp)
    print(f"Part 1: {score(res1)}")
    res2 = solve_part2(inp)
    print(f"Part 2: {score(res2)}")


if __name__ == "__main__":
    main()
