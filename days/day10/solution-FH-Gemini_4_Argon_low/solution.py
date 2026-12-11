from collections import deque
import heapq
import math
from pathlib import Path


def solve_region_part1(region_str: str) -> int:
    grid = region_str.strip().splitlines()
    H, W = len(grid), len(grid[0])
    total_steps = 0

    for r in range(H):
        for c in range(W):
            if grid[r][c] == '@':
                q = deque([(r, c, 0)])
                visited = {(r, c)}
                found = False
                while q:
                    cr, cc, dist = q.popleft()
                    if grid[cr][cc] == 'S':
                        total_steps += dist
                        found = True
                        break
                    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nr, nc = cr + dr, cc + dc
                        if 0 <= nr < H and 0 <= nc < W and grid[nr][nc] != '#' and (nr, nc) not in visited:
                            visited.add((nr, nc))
                            q.append((nr, nc, dist + 1))
                if not found:
                    raise ValueError(f"No shelter found for robot at {(r, c)}")
    return total_steps


def solve_part1(text: str) -> int:
    regions = text.strip().split('\n\n')
    costs = [solve_region_part1(reg) for reg in regions if reg.strip()]
    return math.prod(costs)


def solve_region_part2(region_str: str) -> int:
    grid = region_str.strip().splitlines()
    H, W = len(grid), len(grid[0])

    robots = [
        (r, c)
        for r in range(H)
        for c in range(W)
        if grid[r][c] == '@'
    ]
    num_robots = len(robots)
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    moves_list = []
    dists_list = []
    starts = []
    targets = []

    for r, c in robots:
        q = deque([(r, c)])
        comp = {(r, c): 0}
        coords = [(r, c)]
        target_id = -1
        while q:
            cr, cc = q.popleft()
            cid = comp[(cr, cc)]
            if grid[cr][cc] == 'S':
                target_id = cid
            for dr, dc in dirs:
                nr, nc = cr + dr, cc + dc
                if 0 <= nr < H and 0 <= nc < W and grid[nr][nc] != '#':
                    if (nr, nc) not in comp:
                        comp[(nr, nc)] = len(coords)
                        coords.append((nr, nc))
                        q.append((nr, nc))

        n_nodes = len(coords)
        moves = [[0] * n_nodes for _ in range(4)]
        for cid, (cr, cc) in enumerate(coords):
            for d_idx, (dr, dc) in enumerate(dirs):
                nr, nc = cr + dr, cc + dc
                moves[d_idx][cid] = comp.get((nr, nc), cid)

        dist = [-1] * n_nodes
        dist[target_id] = 0
        q = deque([target_id])
        while q:
            u = q.popleft()
            for d_idx in range(4):
                v = moves[d_idx][u]
                if dist[v] == -1:
                    dist[v] = dist[u] + 1
                    q.append(v)

        moves_list.append(moves)
        dists_list.append(dist)
        starts.append(0)
        targets.append(target_id)

    start_state = tuple(starts)
    target_state = tuple(targets)
    start_h = max(dists_list[i][start_state[i]] for i in range(num_robots))

    pq = [(start_h, 0, start_state)]
    best_g = {start_state: 0}

    while pq:
        f, g, state = heapq.heappop(pq)
        if state == target_state:
            return g
        if g > best_g.get(state, 10**9):
            continue
        ng = g + 1
        for d_idx in range(4):
            nxt = tuple(moves_list[i][d_idx][state[i]] for i in range(num_robots))
            if nxt != state and ng < best_g.get(nxt, 10**9):
                best_g[nxt] = ng
                nh = max(dists_list[i][nxt[i]] for i in range(num_robots))
                heapq.heappush(pq, (ng + nh, ng, nxt))

    raise ValueError("Target state unreachable")


def solve_part2(text: str) -> int:
    regions = text.strip().split('\n\n')
    costs = [solve_region_part2(reg) for reg in regions if reg.strip()]
    return math.prod(costs)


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


if __name__ == '__main__':
    ex_ans1 = solve_part1(EXAMPLE)
    assert ex_ans1 == 48384, f"Expected 48384, got {ex_ans1}"
    ex_regs = EXAMPLE.strip().split('\n\n')
    ex_p2_costs = [solve_region_part2(r) for r in ex_regs]
    assert ex_p2_costs == [21, 16, 34], f"Expected [21, 16, 34], got {ex_p2_costs}"
    ex_ans2 = solve_part2(EXAMPLE)
    assert ex_ans2 == 21 * 16 * 34, f"Expected {21*16*34}, got {ex_ans2}"

    input_path = Path(__file__).resolve().parents[3] / 'inputs' / 'day10' / 'puzzle_input.txt'
    puzzle_text = input_path.read_text()
    print(f"Part 1: {solve_part1(puzzle_text)}")
    print(f"Part 2: {solve_part2(puzzle_text)}")
