from collections import deque
import heapq
from itertools import combinations
from pathlib import Path


DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))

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


def bfs_distances(lines: list[str], start: tuple[int, int]) -> dict[tuple[int, int], int]:
    h, w = len(lines), len(lines[0])
    dists = {start: 0}
    q = deque([start])
    while q:
        y, x = q.popleft()
        d = dists[(y, x)]
        for dy, dx in DIRS:
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and lines[ny][nx] != "#" and (ny, nx) not in dists:
                dists[(ny, nx)] = d + 1
                q.append((ny, nx))
    return dists


def min_instructions_component(
    lines: list[str],
    robots: list[tuple[int, int]],
    shelters: set[tuple[int, int]],
) -> int:
    if len(robots) == 1:
        dists = bfs_distances(lines, robots[0])
        return min(dists[s] for s in shelters if s in dists)

    h, w = len(lines), len(lines[0])
    min_to_shelter: dict[tuple[int, int], int] = {}
    q = deque(shelters)
    for s in shelters:
        min_to_shelter[s] = 0
    while q:
        y, x = q.popleft()
        d = min_to_shelter[(y, x)]
        for dy, dx in DIRS:
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and lines[ny][nx] != "#" and (ny, nx) not in min_to_shelter:
                min_to_shelter[(ny, nx)] = d + 1
                q.append((ny, nx))

    init_state = tuple(sorted(robots))
    init_h = sum(min_to_shelter[pos] for pos in init_state)
    pq = [(init_h, 0, init_state)]
    best = {init_state: 0}

    while pq:
        _, g, state = heapq.heappop(pq)
        if g > best[state]:
            continue
        if all(pos in shelters for pos in state):
            return g
        occupied = set(state)
        for i, (y, x) in enumerate(state):
            for dy, dx in DIRS:
                ny, nx = y + dy, x + dx
                npos = (ny, nx)
                if 0 <= ny < h and 0 <= nx < w and lines[ny][nx] != "#" and npos not in occupied:
                    next_list = list(state)
                    next_list[i] = npos
                    next_state = tuple(sorted(next_list))
                    ng = g + 1
                    if ng < best.get(next_state, 10**18):
                        best[next_state] = ng
                        nh = sum(min_to_shelter[p] for p in next_state)
                        heapq.heappush(pq, (ng + nh, ng, next_state))
    raise ValueError("No valid path to shelters")


def min_instructions_region(region: str) -> int:
    lines = region.splitlines()
    h, w = len(lines), len(lines[0])
    visited: set[tuple[int, int]] = set()
    total = 0

    for y in range(h):
        for x in range(w):
            if lines[y][x] != "#" and (y, x) not in visited:
                comp_robots: list[tuple[int, int]] = []
                comp_shelters: set[tuple[int, int]] = set()
                q = deque([(y, x)])
                visited.add((y, x))
                while q:
                    cy, cx = q.popleft()
                    if lines[cy][cx] == "@":
                        comp_robots.append((cy, cx))
                    elif lines[cy][cx] == "S":
                        comp_shelters.add((cy, cx))
                    for dy, dx in DIRS:
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and lines[ny][nx] != "#" and (ny, nx) not in visited:
                            visited.add((ny, nx))
                            q.append((ny, nx))
                if comp_robots:
                    total += min_instructions_component(lines, comp_robots, comp_shelters)
    return total


def parse_broadcast_components(region: str) -> list[tuple[int, list[list[int]], int, int, list[int]]]:
    lines = region.splitlines()
    h, w = len(lines), len(lines[0])
    visited: set[tuple[int, int]] = set()
    comps: list[tuple[int, list[list[int]], int, int, list[int]]] = []

    for y in range(h):
        for x in range(w):
            if lines[y][x] != "#" and (y, x) not in visited:
                q = deque([(y, x)])
                visited.add((y, x))
                cells: list[tuple[int, int]] = []
                while q:
                    cy, cx = q.popleft()
                    cells.append((cy, cx))
                    for dy, dx in DIRS:
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and lines[ny][nx] != "#" and (ny, nx) not in visited:
                            visited.add((ny, nx))
                            q.append((ny, nx))

                idx_map = {pos: i for i, pos in enumerate(cells)}
                n = len(cells)
                trans = [[0] * 4 for _ in range(n)]
                start = goal = -1
                for i, (cy, cx) in enumerate(cells):
                    if lines[cy][cx] == "@":
                        start = i
                    elif lines[cy][cx] == "S":
                        goal = i
                    for d, (dy, dx) in enumerate(DIRS):
                        trans[i][d] = idx_map.get((cy + dy, cx + dx), i)

                if start == -1:
                    continue

                inf = 10**9
                gd = [inf] * n
                gd[goal] = 0
                gq = deque([goal])
                while gq:
                    u = gq.popleft()
                    for d in range(4):
                        for v in range(n):
                            if trans[v][d] == u and gd[v] == inf:
                                gd[v] = gd[u] + 1
                                gq.append(v)
                comps.append((n, trans, start, goal, gd))
    return comps


def build_pdb(
    comps: list[tuple[int, list[list[int]], int, int, list[int]]],
    subset: tuple[int, ...],
) -> tuple[list[int], list[int], int]:
    inf = 10**9
    m = len(subset)
    sizes = [comps[i][0] for i in subset]
    rev: list[list[list[int]]] = []
    for i in subset:
        n, trans, _, _, _ = comps[i]
        r = [[[] for _ in range(4)] for _ in range(n)]
        for u in range(n):
            for d in range(4):
                r[trans[u][d]][d].append(u)
        rev.append(r)

    strides = [1] * m
    total = 1
    for j in range(m - 1, -1, -1):
        strides[j] = total
        total *= sizes[j]

    goal_code = sum(comps[subset[j]][3] * strides[j] for j in range(m))
    dist = [inf] * total
    dist[goal_code] = 0
    q = deque([goal_code])
    while q:
        code = q.popleft()
        dv = dist[code] + 1
        coords = [0] * m
        tmp = code
        for j in range(m - 1, -1, -1):
            nj = sizes[j]
            coords[j] = tmp % nj
            tmp //= nj
        for d in range(4):
            preds = [rev[j][coords[j]][d] for j in range(m)]
            if not all(preds):
                continue
            acc_list = [0]
            for j in range(m):
                st = strides[j]
                pj = preds[j]
                acc_list = [a + u * st for a in acc_list for u in pj]
            for ncode in acc_list:
                if dist[ncode] == inf:
                    dist[ncode] = dv
                    q.append(ncode)

    start_code = sum(comps[subset[j]][2] * strides[j] for j in range(m))
    return dist, strides, dist[start_code]


def select_pdbs(
    comps: list[tuple[int, list[list[int]], int, int, list[int]]],
    max_states: int = 100_000,
) -> list[tuple[tuple[int, ...], list[int], list[int]]]:
    k = len(comps)
    if k <= 3 or max(c[0] for c in comps) > 100:
        return []

    pair_scores: dict[tuple[int, int], int] = {}
    for i, j in combinations(range(k), 2):
        if comps[i][0] * comps[j][0] <= 5000:
            _, _, d0 = build_pdb(comps, (i, j))
            pair_scores[(i, j)] = pair_scores[(j, i)] = d0
    if not pair_scores:
        return []

    subsets: set[tuple[int, ...]] = set()
    top_pairs = sorted(
        [(d0, i, j) for (i, j), d0 in pair_scores.items() if i < j],
        reverse=True,
    )
    for _, i, j in top_pairs[:6]:
        cur = [i, j]
        prod = comps[i][0] * comps[j][0]
        while True:
            cands = [c for c in range(k) if c not in cur and prod * comps[c][0] <= max_states]
            if not cands:
                break
            best_c = max(cands, key=lambda c: sum(pair_scores.get((c, x), 0) for x in cur))
            cur.append(best_c)
            prod *= comps[best_c][0]
        subsets.add(tuple(sorted(cur)))

    uncovered = set(range(k)) - {c for sub in subsets for c in sub}
    while uncovered:
        first = uncovered.pop()
        cur = [first]
        prod = comps[first][0]
        for c in list(uncovered) + [x for x in range(k) if x != first and x not in uncovered]:
            if c not in cur and prod * comps[c][0] <= max_states:
                cur.append(c)
                prod *= comps[c][0]
                uncovered.discard(c)
        subsets.add(tuple(sorted(cur)))

    return [(sub, *build_pdb(comps, sub)[:2]) for sub in subsets]


def min_broadcast_region(region: str) -> int:
    comps = parse_broadcast_components(region)
    k = len(comps)
    trans_list = [c[1] for c in comps]
    gd_list = [c[4] for c in comps]
    pdbs = select_pdbs(comps)

    def heuristic(u: tuple[int, ...]) -> int:
        h = max(gd_list[i][u[i]] for i in range(k))
        for sub, dist, strides in pdbs:
            code = 0
            for idx, st in zip(sub, strides):
                code += u[idx] * st
            val = dist[code]
            if val > h:
                h = val
        return h

    start = tuple(c[2] for c in comps)
    goal = tuple(c[3] for c in comps)
    pq = [(heuristic(start), 0, start)]
    best = {start: 0}
    inf = 10**9

    while pq:
        _, g, u = heapq.heappop(pq)
        if u == goal:
            return g
        if g > best[u]:
            continue
        ng = g + 1
        for d in range(4):
            v = tuple(trans_list[i][u[i]][d] for i in range(k))
            if ng < best.get(v, inf):
                best[v] = ng
                heapq.heappush(pq, (ng + heuristic(v), ng, v))
    raise ValueError("No valid broadcast sequence")


def solve_part1(text: str) -> int:
    product = 1
    for region in text.strip().split("\n\n"):
        product *= min_instructions_region(region)
    return product


def solve_part2(text: str) -> int:
    product = 1
    for region in text.strip().split("\n\n"):
        product *= min_broadcast_region(region)
    return product


def main() -> None:
    ex_regions = EXAMPLE.strip().split("\n\n")
    assert [min_instructions_region(r) for r in ex_regions] == [28, 36, 48]
    assert solve_part1(EXAMPLE) == 48384
    assert [min_broadcast_region(r) for r in ex_regions] == [21, 16, 34]
    assert solve_part2(EXAMPLE) == 21 * 16 * 34

    puzzle_path = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
    puzzle_text = puzzle_path.read_text()
    print(f"Part 1: {solve_part1(puzzle_text)}")
    print(f"Part 2: {solve_part2(puzzle_text)}")


if __name__ == "__main__":
    main()
