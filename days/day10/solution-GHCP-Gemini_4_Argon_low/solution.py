from collections import deque
from pathlib import Path


def min_instructions_for_region(region_text: str) -> int:
    grid = region_text.strip().splitlines()
    rows, cols = len(grid), len(grid[0])
    robots = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "@":
                robots.append((r, c))

    total_steps = 0
    for sr, sc in robots:
        q = deque([(sr, sc, 0)])
        visited = {(sr, sc)}
        while q:
            r, c, d = q.popleft()
            if grid[r][c] == "S":
                total_steps += d
                break
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in visited:
                    visited.add((nr, nc))
                    q.append((nr, nc, d + 1))
    return total_steps


def solve_part1(text: str) -> int:
    regions = text.strip().split("\n\n")
    product = 1
    for reg in regions:
        product *= min_instructions_for_region(reg)
    return product


def min_broadcast_for_region(region_text: str) -> int:
    import heapq

    grid = region_text.strip().splitlines()
    rows, cols = len(grid), len(grid[0])
    robots = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "@"]
    n = len(robots)

    trans = []
    dir_counts = []
    goals = []
    dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))

    for sr, sc in robots:
        q = deque([(sr, sc)])
        nodes = {(sr, sc): 0}
        order = [(sr, sc)]
        while q:
            r, c = q.popleft()
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in nodes:
                    nodes[(nr, nc)] = len(order)
                    order.append((nr, nc))
                    q.append((nr, nc))

        v_count = len(order)
        t = [[u] * 4 for u in range(v_count)]
        goal = -1
        for u, (r, c) in enumerate(order):
            if grid[r][c] == "S":
                goal = u
            for d_idx, (dr, dc) in enumerate(dirs):
                nr, nc = r + dr, c + dc
                if (nr, nc) in nodes:
                    t[u][d_idx] = nodes[(nr, nc)]

        counts = [None] * v_count
        counts[goal] = (0, 0, 0, 0)
        q = deque([goal])
        while q:
            v = q.popleft()
            vr, vc = order[v]
            for d_idx, (dr, dc) in enumerate(dirs):
                ur, uc = vr - dr, vc - dc
                if (ur, uc) in nodes:
                    u = nodes[(ur, uc)]
                    if counts[u] is None:
                        c_list = list(counts[v])
                        c_list[d_idx] += 1
                        counts[u] = tuple(c_list)
                        q.append(u)

        trans.append(t)
        dir_counts.append(counts)
        goals.append(goal)

    start_state = tuple([0] * n)
    goal_state = tuple(goals)

    def heuristic(state: tuple[int, ...]) -> int:
        u_max = d_max = l_max = r_max = 0
        for i, u in enumerate(state):
            cu, cd, cl, cr = dir_counts[i][u]
            if cu > u_max:
                u_max = cu
            if cd > d_max:
                d_max = cd
            if cl > l_max:
                l_max = cl
            if cr > r_max:
                r_max = cr
        return u_max + d_max + l_max + r_max

    pq = [(heuristic(start_state), 0, start_state)]
    g_score = {start_state: 0}
    while pq:
        _, g, state = heapq.heappop(pq)
        if state == goal_state:
            return g
        if g > g_score[state]:
            continue
        ng = g + 1
        for d_idx in range(4):
            nxt = tuple(trans[i][state[i]][d_idx] for i in range(n))
            if nxt != state and ng < g_score.get(nxt, 10**9):
                g_score[nxt] = ng
                heapq.heappush(pq, (ng + heuristic(nxt), ng, nxt))
    raise RuntimeError("No path found")


def solve_part2(text: str) -> int:
    regions = text.strip().split("\n\n")
    product = 1
    for reg in regions:
        product *= min_broadcast_for_region(reg)
    return product


if __name__ == "__main__":
    input_path = Path("inputs/day10/puzzle_input.txt")
    data = input_path.read_text()
    print(f"Part 1: {solve_part1(data)}")
    print(f"Part 2: {solve_part2(data)}")
