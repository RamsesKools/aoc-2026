from collections import deque
import heapq
import math
from pathlib import Path


def solve_region_part1(region_text: str) -> int:
    lines = region_text.strip().splitlines()
    H, W = len(lines), len(lines[0])
    robots = []
    shelters = set()
    for r in range(H):
        for c in range(W):
            if lines[r][c] == "@":
                robots.append((r, c))
            elif lines[r][c] == "S":
                shelters.add((r, c))

    total_steps = 0
    for sr, sc in robots:
        q = deque([(sr, sc, 0)])
        visited = {(sr, sc)}
        found = False
        while q:
            r, c, d = q.popleft()
            if (r, c) in shelters:
                total_steps += d
                found = True
                break
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < H and 0 <= nc < W and lines[nr][nc] != "#" and (nr, nc) not in visited:
                    visited.add((nr, nc))
                    q.append((nr, nc, d + 1))
        if not found:
            raise ValueError(f"No shelter found for robot at {(sr, sc)}")
    return total_steps


def solve_region_part2(region_text: str) -> int:
    lines = region_text.strip().splitlines()
    H, W = len(lines), len(lines[0])
    robots = []
    for r in range(H):
        for c in range(W):
            if lines[r][c] == "@":
                robots.append((r, c))
    K = len(robots)
    comp_moves = []
    comp_dir_counts = []
    start_state = []
    goal_state = []

    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    opp = [1, 0, 3, 2]

    for sr, sc in robots:
        q = deque([(sr, sc)])
        nodes = {(sr, sc): 0}
        coords = [(sr, sc)]
        goal_idx = None
        while q:
            r, c = q.popleft()
            if lines[r][c] == "S":
                goal_idx = nodes[(r, c)]
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if 0 <= nr < H and 0 <= nc < W and lines[nr][nc] != "#" and (nr, nc) not in nodes:
                    nodes[(nr, nc)] = len(coords)
                    coords.append((nr, nc))
                    q.append((nr, nc))
        if goal_idx is None:
            raise ValueError(f"No shelter found for robot at {(sr, sc)}")

        N = len(coords)
        moves = [[0] * N for _ in range(4)]
        for idx, (r, c) in enumerate(coords):
            for d, (dr, dc) in enumerate(dirs):
                nr, nc = r + dr, c + dc
                moves[d][idx] = nodes.get((nr, nc), idx)

        dir_counts = [None] * N
        dir_counts[goal_idx] = (0, 0, 0, 0)
        q = deque([goal_idx])
        while q:
            u = q.popleft()
            for d in range(4):
                v = moves[opp[d]][u]
                if dir_counts[v] is None:
                    cu = list(dir_counts[u])
                    cu[d] += 1
                    dir_counts[v] = tuple(cu)
                    q.append(v)

        comp_moves.append(moves)
        comp_dir_counts.append(dir_counts)
        start_state.append(0)
        goal_state.append(goal_idx)

    def heuristic(state: tuple[int, ...]) -> int:
        m0 = m1 = m2 = m3 = 0
        for i in range(K):
            c0, c1, c2, c3 = comp_dir_counts[i][state[i]]
            if c0 > m0:
                m0 = c0
            if c1 > m1:
                m1 = c1
            if c2 > m2:
                m2 = c2
            if c3 > m3:
                m3 = c3
        return m0 + m1 + m2 + m3

    start_tuple = tuple(start_state)
    goal_tuple = tuple(goal_state)
    pq = [(heuristic(start_tuple), 0, start_tuple)]
    best_g = {start_tuple: 0}

    while pq:
        f, g, state = heapq.heappop(pq)
        if state == goal_tuple:
            return g
        if g > best_g[state]:
            continue
        ng = g + 1
        for d in range(4):
            nstate = tuple(comp_moves[i][d][state[i]] for i in range(K))
            if nstate == state:
                continue
            if ng < best_g.get(nstate, 1_000_000_000):
                best_g[nstate] = ng
                heapq.heappush(pq, (ng + heuristic(nstate), ng, nstate))

    raise RuntimeError("Goal state unreachable")


def solve_part1(text: str) -> int:
    regions = text.strip().split("\n\n")
    return math.prod(solve_region_part1(reg) for reg in regions)


def solve_part2(text: str) -> int:
    regions = text.strip().split("\n\n")
    return math.prod(solve_region_part2(reg) for reg in regions)


if __name__ == "__main__":
    example = """###################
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

    ex_regions = example.strip().split("\n\n")
    ex_p1 = [solve_region_part1(reg) for reg in ex_regions]
    ex_p2 = [solve_region_part2(reg) for reg in ex_regions]
    assert ex_p1 == [28, 36, 48]
    assert math.prod(ex_p1) == 48384
    assert ex_p2 == [21, 16, 34]
    assert math.prod(ex_p2) == 21 * 16 * 34

    input_path = Path("inputs/day10/puzzle_input.txt")
    input_text = input_path.read_text()
    in_regions = input_text.strip().split("\n\n")
    in_p1 = [solve_region_part1(reg) for reg in in_regions]
    in_p2 = [solve_region_part2(reg) for reg in in_regions]
    print("Part 1 region costs:", in_p1)
    print("Part 1:", math.prod(in_p1))
    print("Part 2 region costs:", in_p2)
    print("Part 2:", math.prod(in_p2))
