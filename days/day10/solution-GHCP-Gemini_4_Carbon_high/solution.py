from collections import deque
import math
from pathlib import Path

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

DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def min_instructions_region_part1(region_str: str) -> int:
    grid = region_str.splitlines()
    h, w = len(grid), len(grid[0])
    visited_comp: set[tuple[int, int]] = set()
    total_steps = 0

    for r in range(h):
        for c in range(w):
            if grid[r][c] == "#" or (r, c) in visited_comp:
                continue

            q = deque([(r, c)])
            visited_comp.add((r, c))
            robots: list[tuple[int, int]] = []
            shelters: set[tuple[int, int]] = set()

            while q:
                cr, cc = q.popleft()
                if grid[cr][cc] == "@":
                    robots.append((cr, cc))
                elif grid[cr][cc] == "S":
                    shelters.add((cr, cc))
                for dr, dc in DIRS:
                    nr, nc = cr + dr, cc + dc
                    if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] != "#" and (nr, nc) not in visited_comp:
                        visited_comp.add((nr, nc))
                        q.append((nr, nc))

            if not robots:
                continue

            if len(robots) == 1:
                sr, sc = robots[0]
                bq = deque([(sr, sc, 0)])
                seen = {(sr, sc)}
                found = False
                while bq:
                    cr, cc, dist = bq.popleft()
                    if (cr, cc) in shelters:
                        total_steps += dist
                        found = True
                        break
                    for dr, dc in DIRS:
                        nr, nc = cr + dr, cc + dc
                        if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] != "#" and (nr, nc) not in seen:
                            seen.add((nr, nc))
                            bq.append((nr, nc, dist + 1))
                if not found:
                    raise ValueError("No shelter reachable for robot")
            else:
                init_state = tuple(sorted(robots))
                sq = deque([(init_state, 0)])
                seen_states = {init_state}
                found = False
                while sq:
                    state, dist = sq.popleft()
                    if all(pos in shelters for pos in state):
                        total_steps += dist
                        found = True
                        break
                    occupied = set(state)
                    for i, (cr, cc) in enumerate(state):
                        for dr, dc in DIRS:
                            nr, nc = cr + dr, cc + dc
                            if (
                                0 <= nr < h
                                and 0 <= nc < w
                                and grid[nr][nc] != "#"
                                and (nr, nc) not in occupied
                            ):
                                next_state = tuple(sorted((*state[:i], (nr, nc), *state[i + 1 :])))
                                if next_state not in seen_states:
                                    seen_states.add(next_state)
                                    sq.append((next_state, dist + 1))
                if not found:
                    raise ValueError("No valid shelter configuration reachable")

    return total_steps


def solve_part1(text: str) -> int:
    regions = [reg for reg in text.strip().split("\n\n") if reg.strip()]
    return math.prod(min_instructions_region_part1(reg) for reg in regions)


def min_instructions_region_part2(region_str: str) -> int:
    grid = region_str.splitlines()
    h, w = len(grid), len(grid[0])
    visited: set[tuple[int, int]] = set()
    trans: list[list[list[int]]] = []
    starts: list[int] = []
    goals: list[int] = []
    dist1: list[list[int]] = []

    for r in range(h):
        for c in range(w):
            if grid[r][c] == "#" or (r, c) in visited:
                continue

            q = deque([(r, c)])
            visited.add((r, c))
            cells: list[tuple[int, int]] = []
            while q:
                cr, cc = q.popleft()
                cells.append((cr, cc))
                for dr, dc in DIRS:
                    nr, nc = cr + dr, cc + dc
                    if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] != "#" and (nr, nc) not in visited:
                        visited.add((nr, nc))
                        q.append((nr, nc))

            comp_robots = [i for i, (cr, cc) in enumerate(cells) if grid[cr][cc] == "@"]
            comp_shelters = [i for i, (cr, cc) in enumerate(cells) if grid[cr][cc] == "S"]
            if not comp_robots:
                continue
            if len(comp_robots) != 1 or len(comp_shelters) != 1:
                raise ValueError("Expected one robot and one shelter per active component")

            idx_map = {pos: i for i, pos in enumerate(cells)}
            n = len(cells)
            t = [[0] * n for _ in range(4)]
            for i, (cr, cc) in enumerate(cells):
                for d_i, (dr, dc) in enumerate(DIRS):
                    t[d_i][i] = idx_map.get((cr + dr, cc + dc), i)

            st = comp_robots[0]
            gl = comp_shelters[0]
            inf = 1_000_000
            d1 = [inf] * n
            d1[gl] = 0
            bq = deque([gl])
            while bq:
                u = bq.popleft()
                for d_i in range(4):
                    for v in range(n):
                        if t[d_i][v] == u and d1[v] == inf:
                            d1[v] = d1[u] + 1
                            bq.append(v)

            trans.append(t)
            starts.append(st)
            goals.append(gl)
            dist1.append(d1)

    m = len(starts)
    if m == 0:
        return 0
    if m == 1:
        return dist1[0][starts[0]]

    if m == 2:
        n0, n1 = len(trans[0][0]), len(trans[1][0])
        d0, d1_arr = dist1[0], dist1[1]
        t0_d, t1_d = trans[0], trans[1]
        inf = 1_000_000
        best_g_2 = [inf] * (n0 * n1)
        sc = starts[0] * n1 + starts[1]
        gc = goals[0] * n1 + goals[1]
        best_g_2[sc] = 0
        h0 = max(d0[starts[0]], d1_arr[starts[1]])
        buckets_2: dict[int, list[tuple[int, int, int]]] = {h0: [(0, starts[0], starts[1])]}
        cur_f = h0
        while True:
            while cur_f not in buckets_2 or not buckets_2[cur_f]:
                cur_f += 1
            g, u0, u1 = buckets_2[cur_f].pop()
            code = u0 * n1 + u1
            if g > best_g_2[code]:
                continue
            if code == gc:
                return g
            ng = g + 1
            for d_i in range(4):
                v0 = t0_d[d_i][u0]
                v1 = t1_d[d_i][u1]
                nc = v0 * n1 + v1
                if ng < best_g_2[nc]:
                    best_g_2[nc] = ng
                    h_val = d0[v0] if d0[v0] >= d1_arr[v1] else d1_arr[v1]
                    buckets_2.setdefault(ng + h_val, []).append((ng, v0, v1))

    start_state = tuple(starts)
    goal_state = tuple(goals)
    h0 = max(dist1[k][starts[k]] for k in range(m))
    buckets: dict[int, list[tuple[int, tuple[int, ...]]]] = {h0: [(0, start_state)]}
    best_g: dict[tuple[int, ...], int] = {start_state: 0}
    cur_f = h0

    while True:
        while cur_f not in buckets or not buckets[cur_f]:
            cur_f += 1
        g, state = buckets[cur_f].pop()
        if g > best_g[state]:
            continue
        if state == goal_state:
            return g
        ng = g + 1
        for d_i in range(4):
            nxt = tuple(trans[k][d_i][state[k]] for k in range(m))
            if ng < best_g.get(nxt, 1_000_000):
                best_g[nxt] = ng
                h_val = max(dist1[k][nxt[k]] for k in range(m))
                buckets.setdefault(ng + h_val, []).append((ng, nxt))


def solve_part2(text: str) -> int:
    regions = [reg for reg in text.strip().split("\n\n") if reg.strip()]
    return math.prod(min_instructions_region_part2(reg) for reg in regions)


def main() -> None:
    example_regions = [reg for reg in EXAMPLE.strip().split("\n\n") if reg.strip()]
    assert [min_instructions_region_part1(reg) for reg in example_regions] == [28, 36, 48]
    assert solve_part1(EXAMPLE) == 48384
    assert [min_instructions_region_part2(reg) for reg in example_regions] == [21, 16, 34]
    assert solve_part2(EXAMPLE) == 21 * 16 * 34

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
    puzzle_text = input_path.read_text()
    print(f"Part 1: {solve_part1(puzzle_text)}")
    print(f"Part 2: {solve_part2(puzzle_text)}")


if __name__ == "__main__":
    main()
