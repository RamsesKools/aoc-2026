from collections import deque
import heapq
from itertools import combinations
from math import prod
from pathlib import Path

EXAMPLE = """###################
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
#########################"""


def min_cost_matching(cost: list[list[int]]) -> int:
    """Hungarian algorithm for min-cost bipartite matching (n <= m)."""
    n = len(cost)
    m = len(cost[0])
    INF = 10**15
    u = [0] * (n + 1)
    v = [0] * (m + 1)
    p = [0] * (m + 1)
    way = [0] * (m + 1)

    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [INF] * (m + 1)
        used = [False] * (m + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = INF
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


def solve_region_part1(region_str: str) -> int:
    grid = [list(line) for line in region_str.strip().splitlines()]
    R, C = len(grid), len(grid[0])
    robots: list[tuple[int, int]] = []
    shelters: list[tuple[int, int]] = []
    for r in range(R):
        for c in range(C):
            if grid[r][c] == "@":
                robots.append((r, c))
            elif grid[r][c] == "S":
                shelters.append((r, c))

    INF = 10**9
    cost_matrix: list[list[int]] = []
    for rr, rc in robots:
        dists = {(rr, rc): 0}
        q = deque([(rr, rc)])
        while q:
            r, c = q.popleft()
            d = dists[(r, c)]
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] != "#" and (nr, nc) not in dists:
                    dists[(nr, nc)] = d + 1
                    q.append((nr, nc))
        cost_matrix.append([dists.get(s, INF) for s in shelters])

    return min_cost_matching(cost_matrix)


def solve_part1(text: str) -> int:
    regions = [reg for reg in text.strip().split("\n\n") if reg.strip()]
    return prod(solve_region_part1(reg) for reg in regions)


def build_region_automata(reg_str: str):
    grid = [list(line) for line in reg_str.strip().splitlines()]
    R, C = len(grid), len(grid[0])
    robots = [(r, c) for r in range(R) for c in range(C) if grid[r][c] == "@"]
    K = len(robots)
    trans = []
    rev_trans = []
    goals = []
    sizes = []
    for i in range(K):
        rr, rc = robots[i]
        vis = {(rr, rc): 0}
        nodes = [(rr, rc)]
        q = deque([(rr, rc)])
        s_idx = -1
        while q:
            r, c = q.popleft()
            if grid[r][c] == "S":
                s_idx = vis[(r, c)]
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] != "#" and (nr, nc) not in vis:
                    vis[(nr, nc)] = len(nodes)
                    nodes.append((nr, nc))
                    q.append((nr, nc))
        N = len(nodes)
        sizes.append(N)
        goals.append(s_idx)
        t_i = []
        rt_i = [[[] for _ in range(N)] for _ in range(4)]
        for d, (dr, dc) in enumerate(((-1, 0), (1, 0), (0, -1), (0, 1))):
            arr = [0] * N
            for u, (r, c) in enumerate(nodes):
                nr, nc = r + dr, c + dc
                v = vis.get((nr, nc), u)
                arr[u] = v
                rt_i[d][v].append(u)
            t_i.append(arr)
        trans.append(t_i)
        rev_trans.append(rt_i)
    return K, sizes, goals, trans, rev_trans


def build_pdb(indices: list[int], sizes: list[int], goals: list[int], rev_trans: list):
    m = len(indices)
    sub_sizes = [sizes[i] for i in indices]
    sub_goals = [goals[i] for i in indices]
    strides = [1] * m
    for k in range(m - 2, -1, -1):
        strides[k] = strides[k + 1] * sub_sizes[k + 1]
    total = strides[0] * sub_sizes[0]
    dist = [-1] * total
    goal_id = sum(sub_goals[k] * strides[k] for k in range(m))
    dist[goal_id] = 0
    q = deque([goal_id])
    rev_scaled = []
    for k, idx in enumerate(indices):
        st = strides[k]
        rt = rev_trans[idx]
        r_k = []
        for d in range(4):
            r_k.append([[p * st for p in rt[d][u]] for u in range(sub_sizes[k])])
        rev_scaled.append(r_k)

    while q:
        curr = q.popleft()
        cd = dist[curr]
        rem = curr
        coords = [0] * m
        for k in range(m):
            coords[k] = rem // strides[k]
            rem %= strides[k]
        for d in range(4):
            lists = [rev_scaled[k][d][coords[k]] for k in range(m)]
            if any(not lst for lst in lists):
                continue
            res = [0]
            for lst in lists:
                res = [x + y for x in res for y in lst]
            for prev_id in res:
                if dist[prev_id] == -1:
                    dist[prev_id] = cd + 1
                    q.append(prev_id)
    return indices, strides, dist


def select_pdbs(K: int, sizes: list[int], goals: list[int], rev_trans: list):
    max_size = max(sizes)
    if K == 1 or prod(sizes) <= 100000:
        return [build_pdb(list(range(K)), sizes, goals, rev_trans)]
    if max_size > 200:
        return [build_pdb([i], sizes, goals, rev_trans) for i in range(K)]
    if K == 3:
        return [build_pdb(list(c), sizes, goals, rev_trans) for c in combinations(range(K), 2)]

    robot_score = [0] * K
    for i, j in combinations(range(K), 2):
        _, _, d = build_pdb([i, j], sizes, goals, rev_trans)
        robot_score[i] += d[0]
        robot_score[j] += d[0]
    order = sorted(range(K), key=lambda i: robot_score[i], reverse=True)
    m = 4 if max_size**4 <= 100000 else 3
    subsets = []
    anchors = order[:2]
    rest = order[2:]
    step = m - len(anchors)
    for idx in range(0, len(rest), step):
        sub = sorted(anchors + rest[idx : idx + step])
        subsets.append(sub)
    for idx in range(0, K - m + 1, max(1, m // 2)):
        sub = sorted(order[idx : idx + m])
        if sub not in subsets:
            subsets.append(sub)
    return [build_pdb(sub, sizes, goals, rev_trans) for sub in subsets]


def solve_region_part2(region_str: str) -> int:
    K, sizes, goals, trans, rev_trans = build_region_automata(region_str)
    pdbs = select_pdbs(K, sizes, goals, rev_trans)
    if len(pdbs) == 1 and len(pdbs[0][0]) == K:
        return pdbs[0][2][0]

    def h(state: tuple[int, ...]) -> int:
        mx = 0
        for indices, strides, dist in pdbs:
            idx_val = 0
            for k, i in enumerate(indices):
                idx_val += state[i] * strides[k]
            v = dist[idx_val]
            if v > mx:
                mx = v
        return mx

    start = tuple([0] * K)
    goal = tuple(goals)
    pq = [(h(start), 0, start)]
    best_g = {start: 0}
    while pq:
        f, g, u = heapq.heappop(pq)
        if u == goal:
            return g
        if g > best_g[u]:
            continue
        for d in range(4):
            v = tuple(trans[i][d][u[i]] for i in range(K))
            ng = g + 1
            if ng < best_g.get(v, 10**9):
                best_g[v] = ng
                heapq.heappush(pq, (ng + h(v), ng, v))
    raise RuntimeError("Goal unreachable")


def solve_part2(text: str) -> int:
    regions = [reg for reg in text.strip().split("\n\n") if reg.strip()]
    return prod(solve_region_part2(reg) for reg in regions)


if __name__ == "__main__":
    assert solve_part1(EXAMPLE) == 48384, f"Expected 48384, got {solve_part1(EXAMPLE)}"
    assert solve_part2(EXAMPLE) == 21 * 16 * 34, f"Expected {21 * 16 * 34}, got {solve_part2(EXAMPLE)}"
    input_path = Path("inputs/day10/puzzle_input.txt")
    puzzle_text = input_path.read_text()
    ans1 = solve_part1(puzzle_text)
    print(f"Part 1: {ans1}")
    ans2 = solve_part2(puzzle_text)
    print(f"Part 2: {ans2}")
