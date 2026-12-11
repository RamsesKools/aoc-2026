import heapq
from collections import deque
from pathlib import Path


def parse_regions(text: str) -> list[list[str]]:
    return [block.splitlines() for block in text.strip().split("\n\n") if block.strip()]


def bfs_distances(grid: list[str], start: tuple[int, int]) -> dict[tuple[int, int], int]:
    h, w = len(grid), len(grid[0])
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        d = dist[(r, c)] + 1
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] != "#" and (nr, nc) not in dist:
                dist[(nr, nc)] = d
                q.append((nr, nc))
    return dist


def hungarian(cost: list[list[int]]) -> int:
    n = len(cost)
    m = len(cost[0])
    u = [0] * (n + 1)
    v = [0] * (m + 1)
    p = [0] * (m + 1)
    way = [0] * (m + 1)
    inf = 10**18

    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [inf] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = inf
            j1 = 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(m + 1):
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


def solve_region_part1(grid: list[str]) -> int:
    robots = []
    shelters = []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "@":
                robots.append((r, c))
            elif ch == "S":
                shelters.append((r, c))

    inf = 10**12
    cost = []
    for rob in robots:
        dists = bfs_distances(grid, rob)
        cost.append([dists.get(sh, inf) for sh in shelters])

    return hungarian(cost)


def solve_part1(text: str) -> int:
    prod = 1
    for grid in parse_regions(text):
        prod *= solve_region_part1(grid)
    return prod


def extract_components(grid: list[str]):
    h, w = len(grid), len(grid[0])
    seen = set()
    comps = []
    dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))
    for r in range(h):
        for c in range(w):
            if grid[r][c] != "#" and (r, c) not in seen:
                q = deque([(r, c)])
                seen.add((r, c))
                cells = []
                while q:
                    cr, cc = q.popleft()
                    cells.append((cr, cc))
                    for dr, dc in dirs:
                        nr, nc = cr + dr, cc + dc
                        if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] != "#" and (nr, nc) not in seen:
                            seen.add((nr, nc))
                            q.append((nr, nc))
                idx_map = {pos: i for i, pos in enumerate(cells)}
                start = next(idx_map[pos] for pos in cells if grid[pos[0]][pos[1]] == "@")
                goal = next(idx_map[pos] for pos in cells if grid[pos[0]][pos[1]] == "S")
                n = len(cells)
                nxt = [[0] * n for _ in range(4)]
                rev = [[[] for _ in range(n)] for _ in range(4)]
                for i, (cr, cc) in enumerate(cells):
                    for d, (dr, dc) in enumerate(dirs):
                        nr, nc = cr + dr, cc + dc
                        ni = idx_map.get((nr, nc), i)
                        nxt[d][i] = ni
                        rev[d][ni].append(i)
                comps.append((n, start, goal, nxt, rev))
    return comps


def single_dists(n: int, goal: int, rev: list[list[list[int]]]) -> list[int]:
    dist = [-1] * n
    dist[goal] = 0
    q = deque([goal])
    while q:
        u = q.popleft()
        nd = dist[u] + 1
        for d in range(4):
            for p in rev[d][u]:
                if dist[p] == -1:
                    dist[p] = nd
                    q.append(p)
    return dist


def pair_dists(comp_a, comp_b) -> list[int]:
    na, _, ga, _, reva = comp_a
    nb, _, gb, _, revb = comp_b
    dist = [-1] * (na * nb)
    g = ga * nb + gb
    dist[g] = 0
    q = deque([g])
    while q:
        state = q.popleft()
        ua, ub = divmod(state, nb)
        nd = dist[state] + 1
        for d in range(4):
            pa_list = reva[d][ua]
            pb_list = revb[d][ub]
            for pa in pa_list:
                base = pa * nb
                for pb in pb_list:
                    ns = base + pb
                    if dist[ns] == -1:
                        dist[ns] = nd
                        q.append(ns)
    return dist


def solve_region_part2(grid: list[str]) -> int:
    comps = extract_components(grid)
    k = len(comps)
    start_state = tuple(c[1] for c in comps)
    goal_state = tuple(c[2] for c in comps)
    if start_state == goal_state:
        return 0

    nxts = [c[3] for c in comps]

    if k == 2:
        d1 = [single_dists(c[0], c[2], c[4]) for c in comps]

        def heuristic(st: tuple[int, ...]) -> int:
            a, b = d1[0][st[0]], d1[1][st[1]]
            return a if a > b else b
    else:
        pairs = []
        for i in range(k):
            for j in range(i + 1, k):
                nb = comps[j][0]
                pd = pair_dists(comps[i], comps[j])
                pairs.append((i, j, nb, pd))

        def heuristic(st: tuple[int, ...]) -> int:
            best = 0
            for i, j, nb, pd in pairs:
                v = pd[st[i] * nb + st[j]]
                if v > best:
                    best = v
            return best

    g_score = {start_state: 0}
    h0 = heuristic(start_state)
    pq = [(h0, 0, start_state)]

    while pq:
        f, g, st = heapq.heappop(pq)
        if st == goal_state:
            return g
        if g > g_score[st]:
            continue
        ng = g + 1
        for d in range(4):
            nxt_st = tuple(nxts[i][d][st[i]] for i in range(k))
            if nxt_st == st:
                continue
            prev_g = g_score.get(nxt_st)
            if prev_g is None or ng < prev_g:
                g_score[nxt_st] = ng
                heapq.heappush(pq, (ng + heuristic(nxt_st), ng, nxt_st))

    raise ValueError("No solution found")


def solve_part2(text: str) -> int:
    prod = 1
    for grid in parse_regions(text):
        prod *= solve_region_part2(grid)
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
    ex_regions = parse_regions(EXAMPLE)
    ex_vals = [solve_region_part1(r) for r in ex_regions]
    assert ex_vals == [28, 36, 48], f"Expected [28, 36, 48], got {ex_vals}"
    assert solve_part1(EXAMPLE) == 48384

    ex_vals2 = [solve_region_part2(r) for r in ex_regions]
    assert ex_vals2 == [21, 16, 34], f"Expected [21, 16, 34], got {ex_vals2}"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
    text = input_path.read_text()
    regions = parse_regions(text)
    vals = [solve_region_part1(r) for r in regions]
    print("Part 1 region mins:", vals)
    print("Part 1:", solve_part1(text))

    vals2 = []
    for idx, r in enumerate(regions):
        v = solve_region_part2(r)
        print(f"Part 2 region {idx}: {v}", flush=True)
        vals2.append(v)
    prod2 = 1
    for v in vals2:
        prod2 *= v
    print("Part 2:", prod2)


if __name__ == "__main__":
    main()
