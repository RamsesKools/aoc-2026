import heapq
from collections import deque
from pathlib import Path


def solve_region(region: str) -> int:
    grid = region.splitlines()
    rows, cols = len(grid), len(grid[0])
    robots = []
    shelters = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "@":
                robots.append((r, c))
            elif grid[r][c] == "S":
                shelters.append((r, c))

    n = len(robots)
    assert n == len(shelters)
    shelter_idx = {pos: j for j, pos in enumerate(shelters)}
    inf = 10**9
    dist = [[inf] * n for _ in range(n)]

    for i, (sr, sc) in enumerate(robots):
        q = deque([(sr, sc, 0)])
        seen = {(sr, sc)}
        while q:
            r, c, d = q.popleft()
            if (r, c) in shelter_idx:
                dist[i][shelter_idx[(r, c)]] = d
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    q.append((nr, nc, d + 1))

    dp = [inf] * (1 << n)
    dp[0] = 0
    for mask in range(1 << n):
        i = mask.bit_count()
        if i >= n:
            continue
        base = dp[mask]
        if base == inf:
            continue
        for j in range(n):
            if not (mask & (1 << j)):
                nxt = mask | (1 << j)
                val = base + dist[i][j]
                if val < dp[nxt]:
                    dp[nxt] = val

    return dp[(1 << n) - 1]


def solve_part1(data: str) -> int:
    regions = data.strip().split("\n\n")
    ans = 1
    for region in regions:
        ans *= solve_region(region)
    return ans


def solve_region_p2(region: str) -> int:
    grid = region.splitlines()
    rows, cols = len(grid), len(grid[0])
    robots = []
    shelters = set()
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "@":
                robots.append((r, c))
            elif grid[r][c] == "S":
                shelters.add((r, c))

    inf = 10**9
    dist = [[inf] * cols for _ in range(rows)]
    q = deque()
    for sr, sc in shelters:
        dist[sr][sc] = 0
        q.append((sr, sc))
    while q:
        r, c = q.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and dist[nr][nc] > dist[r][c] + 1:
                dist[nr][nc] = dist[r][c] + 1
                q.append((nr, nc))

    start = tuple(robots)

    def h(state: tuple[tuple[int, int], ...]) -> int:
        return max(dist[r][c] for r, c in state)

    pq = [(h(start), 0, start)]
    best = {start: 0}
    dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))
    while pq:
        _, g, state = heapq.heappop(pq)
        if g > best.get(state, inf):
            continue
        if all(pos in shelters for pos in state):
            return g
        for dr, dc in dirs:
            nxt = []
            for r, c in state:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                    nxt.append((nr, nc))
                else:
                    nxt.append((r, c))
            nxt_t = tuple(nxt)
            if g + 1 < best.get(nxt_t, inf):
                best[nxt_t] = g + 1
                heapq.heappush(pq, (g + 1 + h(nxt_t), g + 1, nxt_t))
    return -1


def solve_part2(data: str) -> int:
    regions = data.strip().split("\n\n")
    ans = 1
    for region in regions:
        ans *= solve_region_p2(region)
    return ans


def main() -> None:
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
    assert solve_part1(example) == 48384
    assert solve_part2(example) == 21 * 16 * 34

    input_path = Path("inputs/day10/puzzle_input.txt")
    data = input_path.read_text()
    print("Part 1:", solve_part1(data))
    print("Part 2:", solve_part2(data))


if __name__ == "__main__":
    main()
