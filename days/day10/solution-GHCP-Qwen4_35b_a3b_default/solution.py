"""Day 10: Icy Expanse — Advent of Code 2026.

Each region is a grid of paths ('.'), crystals ('#'), robots ('@') and
shelters ('S'). Robots may only stand on paths or shelters.

Part One: each robot may be sent its own instructions, so the fewest total
instructions is a minimum-cost perfect matching between robots and shelters,
with costs given by grid shortest paths (BFS). The answer is the product of
the per-region minima.

Part Two (broadcast mode): a single instruction is sent to every robot at
once, and each robot steps that way if it can (else it stays). We want the
fewest instructions so that every robot is on a shelter at the same time.
This is a breadth-first search over the joint state (one cell index per
robot). The answer is again the product of the per-region minima.
"""

from collections import deque
from pathlib import Path

WALKABLE = {".", "S", "@"}  # '@' marks a path tile with a robot on it


def parse_regions(text: str) -> list[list[str]]:
    return [r.split("\n") for r in text.strip().split("\n\n") if r.strip()]


def parse_region(lines: list[str]) -> tuple[list[list[str]], list[tuple[int, int]], list[tuple[int, int]]]:
    grid = [list(line) for line in lines]
    robots: list[tuple[int, int]] = []
    shelters: list[tuple[int, int]] = []
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == "@":
                robots.append((y, x))
            elif ch == "S":
                shelters.append((y, x))
    return grid, robots, shelters


def bfs(grid: list[list[str]], start: tuple[int, int]) -> list[list[int]]:
    h, w = len(grid), len(grid[0])
    dist = [[-1] * w for _ in range(h)]
    sy, sx = start
    dist[sy][sx] = 0
    q = deque([start])
    while q:
        y, x = q.popleft()
        d = dist[y][x]
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and grid[ny][nx] in WALKABLE and dist[ny][nx] < 0:
                dist[ny][nx] = d + 1
                q.append((ny, nx))
    return dist


def min_assignment(costs: list[list[int]]) -> int:
    """Minimum-cost perfect matching on a square cost matrix (bitmask DP)."""
    n = len(costs)
    full = (1 << n) - 1
    dp = [float("inf")] * (1 << n)
    dp[0] = 0
    for mask in range(1 << n):
        if dp[mask] == float("inf"):
            continue
        robot = bin(mask).count("1")  # next robot to assign
        if robot == n:
            continue
        for shelter in range(n):
            if not (mask >> shelter) & 1:
                nxt = mask | (1 << shelter)
                val = dp[mask] + costs[robot][shelter]
                if val < dp[nxt]:
                    dp[nxt] = val
    return dp[full]


def region_broadcast_instructions(lines: list[str]) -> int:
    """Fewest broadcast instructions so every robot sits on a shelter at once.

    In broadcast mode one instruction is sent to all robots at once: each
    robot steps in that direction if the target tile is not a crystal, and
    otherwise stays put. Robots in a shelter still obey instructions. We run
    a breadth-first search over the joint state (one cell index per robot),
    packed into a single integer, and return the first depth where every
    robot occupies a shelter tile.
    """
    grid = [list(line) for line in lines]
    h, w = len(grid), len(grid[0])
    # Map every walkable tile to a compact cell index.
    cell_id: dict[tuple[int, int], int] = {}
    cells: list[tuple[int, int]] = []
    for y in range(h):
        for x in range(w):
            if grid[y][x] != "#":
                cell_id[(y, x)] = len(cells)
                cells.append((y, x))
    n_cells = len(cells)
    # nxt[cell][direction] = cell index after that instruction (self if blocked).
    steps = ((-1, 0), (1, 0), (0, -1), (0, 1))
    nxt = [[0] * 4 for _ in range(n_cells)]
    for idx, (y, x) in enumerate(cells):
        for di, (dy, dx) in enumerate(steps):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and grid[ny][nx] != "#":
                nxt[idx][di] = cell_id[(ny, nx)]
            else:
                nxt[idx][di] = idx
    robots = tuple(sorted(
        cell_id[(y, x)] for y in range(h) for x in range(w) if grid[y][x] == "@"
    ))
    shelters = {
        cell_id[(y, x)] for y in range(h) for x in range(w) if grid[y][x] == "S"
    }
    if not robots:
        return 0
    bits = max(1, (n_cells - 1).bit_length())
    mask = (1 << bits) - 1

    def encode(state: tuple[int, ...]) -> int:
        v = 0
        for i, p in enumerate(state):
            v |= p << (bits * i)
        return v

    start = robots
    if all(p in shelters for p in start):
        return 0
    frontier = [encode(start)]
    seen = set(frontier)
    depth = 0
    while frontier:
        depth += 1
        nxt_frontier: list[int] = []
        for v in frontier:
            state = [(v >> (bits * i)) & mask for i in range(len(robots))]
            for di in range(4):
                nv = 0
                for i, p in enumerate(state):
                    nv |= nxt[p][di] << (bits * i)
                if nv not in seen:
                    seen.add(nv)
                    nxt_frontier.append(nv)
        for nv in nxt_frontier:
            state = [(nv >> (bits * i)) & mask for i in range(len(robots))]
            if all(p in shelters for p in state):
                return depth
        frontier = nxt_frontier
    raise AssertionError("no broadcast sequence reaches all shelters")


def region_min_instructions(lines: list[str]) -> int:
    grid, robots, shelters = parse_region(lines)
    assert len(robots) == len(shelters), "each region must have equal robots and shelters"
    n = len(robots)
    if n == 0:
        return 0
    # Distance from every shelter to every robot (grid is undirected).
    # Unreachable pairs get a large sentinel cost; a perfect matching using
    # only reachable pairs must exist for the puzzle to have an answer.
    UNREACHABLE = 10**9
    costs = [[UNREACHABLE] * n for _ in range(n)]
    for s, (sy, sx) in enumerate(shelters):
        dist = bfs(grid, (sy, sx))
        for r, (ry, rx) in enumerate(robots):
            d = dist[ry][rx]
            if d >= 0:
                costs[r][s] = d
    total = min_assignment(costs)
    assert total < UNREACHABLE, "no perfect robot-to-shelter matching exists"
    return total


def solve(text: str) -> int:
    product = 1
    for region in parse_regions(text):
        product *= region_min_instructions(region)
    return product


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
#########################"""


def solve_broadcast(text: str) -> int:
    product = 1
    for region in parse_regions(text):
        product *= region_broadcast_instructions(region)
    return product


def main() -> None:
    # Self-check against the examples in part1.md.
    example_results = [region_min_instructions(r) for r in parse_regions(EXAMPLE)]
    assert example_results == [28, 36, 48], f"example check failed: {example_results}"
    assert solve(EXAMPLE) == 48384
    print("part one example check passed: per-region", example_results, "product", solve(EXAMPLE))

    # Self-check against the examples in part2.md (broadcast mode).
    example_broadcast = [region_broadcast_instructions(r) for r in parse_regions(EXAMPLE)]
    assert example_broadcast == [21, 16, 34], f"broadcast example check failed: {example_broadcast}"
    print("part two example check passed: per-region", example_broadcast)

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
    text = input_path.read_text()
    per_region = [region_min_instructions(r) for r in parse_regions(text)]
    print("part one per-region minima:", per_region)
    print("part one answer:", solve(text))

    per_region_broadcast = [region_broadcast_instructions(r) for r in parse_regions(text)]
    print("part two per-region minima:", per_region_broadcast)
    print("part two answer:", solve_broadcast(text))


if __name__ == "__main__":
    main()