"""Advent of Code 2026, Day 10: Icy Expanse (Part One).

Each region is a grid of paths (.), crystals (#), robots (@) and shelters (S).
One instruction moves one robot one tile up/down/left/right; robots may only
stand on paths or shelters, and no two robots may share a tile at the same
time, so every robot must end up in its own shelter. For each region the fewest
instructions is a min-cost assignment of robots to shelters (edge weights are
BFS distances); the answer is the product of the per-region minima.
"""

from collections import deque
from pathlib import Path
import heapq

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

INF = float("inf")


def parse_regions(text: str) -> list[list[str]]:
    return [block.split("\n") for block in text.strip().split("\n\n")]


def bfs(grid: list[str], start: tuple[int, int]) -> list[list[int]]:
    """Shortest instruction count from `start` to every reachable passable tile."""
    rows, cols = len(grid), len(grid[0])
    r0, c0 = start
    dist = [[-1] * cols for _ in range(rows)]
    dist[r0][c0] = 0
    queue = deque([(r0, c0)])
    while queue:
        r, c = queue.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and dist[nr][nc] < 0:
                dist[nr][nc] = dist[r][c] + 1
                queue.append((nr, nc))
    return dist


def region_cost(grid: list[str]) -> int:
    robots = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "@"]
    shelters = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "S"]
    assert len(robots) == len(shelters), "every robot needs its own shelter"
    n = len(robots)
    # cost[i][j]: fewest instructions to move robot i onto shelter j (-1 = unreachable)
    from_shelters = [bfs(grid, s) for s in shelters]
    cost = [[from_shelters[j][r][c] for j in range(n)] for r, c in robots]
    # Min-cost assignment via subset DP: dp[mask] = cheapest way to place the
    # first popcount(mask) robots on exactly the shelters in mask.
    dp = [INF] * (1 << n)
    dp[0] = 0
    for mask in range(1 << n):
        here = dp[mask]
        if here == INF:
            continue
        i = bin(mask).count("1")
        if i == n:
            continue
        for j in range(n):
            if mask & (1 << j) or cost[i][j] < 0:
                continue
            nxt = mask | (1 << j)
            if here + cost[i][j] < dp[nxt]:
                dp[nxt] = here + cost[i][j]
    assert dp[(1 << n) - 1] < INF, "no valid assignment"
    return dp[(1 << n) - 1]


def part_one(text: str) -> int:
    product = 1
    for grid in parse_regions(text):
        product *= region_cost(grid)
    return product


def region_cost_broadcast(grid: list[str]) -> int:
    """Fewest broadcast instructions so that every robot ends on a shelter.

    One instruction is sent to all robots: each robot steps one tile in that
    direction if the tile is passable (not a crystal) and does nothing
    otherwise; robots on shelters move like any other robot. Each robot sits
    in its own connected component with exactly one shelter, so robots can
    never block each other and each robot's shelter is well defined.

    Search: A* over joint robot states, transitions = the four directions.
    Heuristic = max over robots of the BFS distance from its current tile to
    its shelter; admissible and consistent (any instruction sequence that
    parks every robot must move each robot at least its own shortest way).
    """
    rows, cols = len(grid), len(grid[0])
    is_shelter = [ch == "S" for row in grid for ch in row]
    # move[k][t]: tile index after direction k from tile t (t itself if blocked)
    move = []
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        step = []
        for r in range(rows):
            for c in range(cols):
                t = r * cols + c
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                    step.append(nr * cols + nc)
                else:
                    step.append(t)
        move.append(step)
    robots = tuple(r * cols + c for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "@")
    shelters = [r * cols + c for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "S"]

    def bfs_from(src: int) -> list[int]:
        dist = [-1] * (rows * cols)
        dist[src] = 0
        queue = deque([src])
        while queue:
            t = queue.popleft()
            r, c = divmod(t, cols)
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                    nt = nr * cols + nc
                    if dist[nt] < 0:
                        dist[nt] = dist[t] + 1
                        queue.append(nt)
        return dist

    # Distance tables to each robot's own shelter (the only shelter reachable
    # from that robot's component).
    dist_tables = []
    for robot in robots:
        reach = bfs_from(robot)
        own = [s for s in shelters if reach[s] >= 0]
        assert len(own) == 1, "robot component must hold exactly one shelter"
        dist_tables.append(bfs_from(own[0]))

    start = robots
    if all(is_shelter[t] for t in start):
        return 0
    best_g = {start: 0}
    open_heap = [(max(dist_tables[i][start[i]] for i in range(len(robots))), 0, start)]
    expanded = 0
    while open_heap:
        _, g, state = heapq.heappop(open_heap)
        if best_g.get(state, None) != g:  # stale heap entry
            continue
        if all(is_shelter[t] for t in state):
            return g
        expanded += 1
        if expanded > 20_000_000:
            raise AssertionError("broadcast search exploded")
        for k in range(4):
            nxt = tuple(move[k][t] for t in state)
            ng = g + 1
            if best_g.get(nxt, None) is None or best_g[nxt] > ng:
                best_g[nxt] = ng
                h = max(dist_tables[i][nxt[i]] for i in range(len(robots)))
                heapq.heappush(open_heap, (ng + h, ng, nxt))
    raise AssertionError("no broadcast solution")


def part_two(text: str) -> int:
    product = 1
    for grid in parse_regions(text):
        product *= region_cost_broadcast(grid)
    return product


def main() -> None:
    # Self-test on the examples from part1.md: 28 * 36 * 48 = 48384.
    example_costs = [region_cost(grid) for grid in parse_regions(EXAMPLE)]
    assert example_costs == [28, 36, 48], example_costs
    assert part_one(EXAMPLE) == 48384

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
    text = input_path.read_text()
    costs = [region_cost(grid) for grid in parse_regions(text)]
    print("per-region minima:", costs)
    print("part one:", part_one(text))

    # Self-test on the examples from part2.md: 21 * 16 * 34 = 11424.
    example_costs = [region_cost_broadcast(grid) for grid in parse_regions(EXAMPLE)]
    assert example_costs == [21, 16, 34], example_costs
    assert part_two(EXAMPLE) == 11424

    costs = [region_cost_broadcast(grid) for grid in parse_regions(text)]
    print("per-region broadcast minima:", costs)
    print("part two:", part_two(text))


if __name__ == "__main__":
    main()