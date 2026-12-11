from collections import deque
import heapq
from pathlib import Path

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def bfs_distances(grid: list[str], start: tuple[int, int]) -> dict[tuple[int, int], int]:
    rows = len(grid)
    cols = len(grid[0])
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        d = dist[(r, c)]
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in dist:
                dist[(nr, nc)] = d + 1
                q.append((nr, nc))
    return dist


def hungarian(cost: list[list[int]]) -> int:
    """Minimum weight perfect matching for an n x n cost matrix."""
    n = len(cost)
    u = [0] * (n + 1)
    v = [0] * (n + 1)
    p = [0] * (n + 1)
    way = [0] * (n + 1)
    INF = 10**18

    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [INF] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = INF
            j1 = 0
            for j in range(1, n + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break

    return -v[0]


def solve_region_part1(region_text: str) -> int:
    grid = region_text.strip().splitlines()
    robots = []
    shelters = []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "@":
                robots.append((r, c))
            elif ch == "S":
                shelters.append((r, c))
    assert len(robots) == len(shelters)
    n = len(robots)
    INF = 10**12
    cost = [[INF] * n for _ in range(n)]
    for i, rob in enumerate(robots):
        dists = bfs_distances(grid, rob)
        for j, sh in enumerate(shelters):
            if sh in dists:
                cost[i][j] = dists[sh]
    return hungarian(cost)


def solve_part1(text: str) -> int:
    regions = [b for b in text.strip().split("\n\n") if b.strip()]
    prod = 1
    for reg in regions:
        prod *= solve_region_part1(reg)
    return prod


def parse_region_components(region_text: str):
    grid = region_text.strip().splitlines()
    rows, cols = len(grid), len(grid[0])
    robots = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "@":
                robots.append((r, c))

    comps = []
    for rob in robots:
        idx_map = {rob: 0}
        nodes = [rob]
        q = deque([rob])
        shelter_idx = None
        while q:
            r, c = q.popleft()
            if grid[r][c] == "S":
                shelter_idx = idx_map[(r, c)]
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in idx_map:
                    idx_map[(nr, nc)] = len(nodes)
                    nodes.append((nr, nc))
                    q.append((nr, nc))
        assert shelter_idx is not None
        m = len(nodes)
        trans = [[0] * m for _ in range(4)]
        for u, (r, c) in enumerate(nodes):
            for d, (dr, dc) in enumerate(DIRS):
                nr, nc = r + dr, c + dc
                trans[d][u] = idx_map.get((nr, nc), u)

        dist = [-1] * m
        dist[shelter_idx] = 0
        q2 = deque([shelter_idx])
        while q2:
            u = q2.popleft()
            for d in range(4):
                v = trans[d][u]
                if dist[v] == -1:
                    dist[v] = dist[u] + 1
                    q2.append(v)
        comps.append((m, 0, shelter_idx, trans, dist))
    return comps


def compute_pair_dist(comp_a, comp_b) -> list[int]:
    ma, _, sa, ta, _ = comp_a
    mb, _, sb, tb, _ = comp_b
    rev_a = [[[] for _ in range(ma)] for _ in range(4)]
    for d in range(4):
        for u in range(ma):
            rev_a[d][ta[d][u]].append(u)
    rev_b = [[[] for _ in range(mb)] for _ in range(4)]
    for d in range(4):
        for u in range(mb):
            rev_b[d][tb[d][u]].append(u)

    INF = 10**9
    dist = [INF] * (ma * mb)
    goal = sa * mb + sb
    dist[goal] = 0
    q = deque([goal])
    while q:
        state = q.popleft()
        nd = dist[state] + 1
        ua = state // mb
        ub = state % mb
        for d in range(4):
            ra = rev_a[d][ua]
            if not ra:
                continue
            rb = rev_b[d][ub]
            if not rb:
                continue
            for pa in ra:
                base = pa * mb
                for pb in rb:
                    pstate = base + pb
                    if dist[pstate] == INF:
                        dist[pstate] = nd
                        q.append(pstate)
    return dist


def solve_region_part2(region_text: str) -> int:
    comps = parse_region_components(region_text)
    k = len(comps)
    start = tuple(c[1] for c in comps)
    goal = tuple(c[2] for c in comps)
    trans = [c[3] for c in comps]
    dists = [c[4] for c in comps]
    ms = [c[0] for c in comps]

    use_pairs = k >= 3 and max(ms) <= 150
    pair_dists = []
    if use_pairs:
        for i in range(k):
            for j in range(i + 1, k):
                pd = compute_pair_dist(comps[i], comps[j])
                pair_dists.append((i, j, ms[j], pd))

    def heuristic(state: tuple[int, ...]) -> int:
        h = 0
        if use_pairs:
            for i, j, mj, pd in pair_dists:
                v = pd[state[i] * mj + state[j]]
                if v > h:
                    h = v
        else:
            for i in range(k):
                v = dists[i][state[i]]
                if v > h:
                    h = v
        return h

    pq = [(heuristic(start), 0, start)]
    g_score = {start: 0}

    while pq:
        _, g, state = heapq.heappop(pq)
        if g > g_score[state]:
            continue
        if state == goal:
            return g
        ng = g + 1
        for d in range(4):
            nxt = tuple(trans[i][d][state[i]] for i in range(k))
            if nxt not in g_score or ng < g_score[nxt]:
                g_score[nxt] = ng
                heapq.heappush(pq, (ng + heuristic(nxt), ng, nxt))
    raise RuntimeError("No solution found")


def solve_part2(text: str) -> int:
    regions = [b for b in text.strip().split("\n\n") if b.strip()]
    prod = 1
    for reg in regions:
        prod *= solve_region_part2(reg)
    return prod


EXAMPLE = """\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""


def main() -> None:
    ex_regions = EXAMPLE.strip().split("\n\n")
    assert [solve_region_part1(r) for r in ex_regions] == [28, 36, 48]
    assert solve_part1(EXAMPLE) == 48384
    assert [solve_region_part2(r) for r in ex_regions] == [21, 16, 34]
    assert solve_part2(EXAMPLE) == 21 * 16 * 34

    text = Path("inputs/day10/puzzle_input.txt").read_text()
    print("Part 1:", solve_part1(text))
    print("Part 2:", solve_part2(text))


if __name__ == "__main__":
    main()
