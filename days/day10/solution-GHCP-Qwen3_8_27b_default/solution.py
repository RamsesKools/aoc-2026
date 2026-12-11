"""Day 10: Icy Expanse (Part Two, broadcast mode).

Broadcast mode: one instruction is applied to ALL robots at once; a robot moves
in the given direction only if the target tile is walkable and not also targeted
by another robot (otherwise it stays). Robots are indistinguishable, so a
state is the set of occupied cells and the goal is that this set equals the set
of shelters.

The fewest instructions for a region is the shortest path in the configuration
graph (BFS over instruction steps, one per broadcast). We search with A* using
the admissible heuristic: the largest, over all robots, of the individual
shortest-path distance from that robot to the nearest shelter. The final answer
is the product of the per-region minima.
"""
import os
from collections import defaultdict, deque
import heapq

WALKABLE = {".", "@", "S"}
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def parse_region(region):
    grid = [list(r) for r in region.splitlines() if r != ""]
    robots = [(y, x) for y, row in enumerate(grid)
              for x, c in enumerate(row) if c == "@"]
    shelters = [(y, x) for y, row in enumerate(grid)
                for x, c in enumerate(row) if c == "S"]
    walk = set((y, x) for y, row in enumerate(grid)
               for x, c in enumerate(row) if c in WALKABLE)
    return grid, robots, shelters, walk


def successors(grid, walk, robots):
    """Yield the next robot tuple after each broadcast direction."""
    rows = len(grid)
    cols = len(grid[0])
    for dy, dx in DIRS:
        intended = {}
        for i, (y, x) in enumerate(robots):
            ny, nx = y + dy, x + dx
            if 0 <= ny < rows and 0 <= nx < cols and (ny, nx) in walk:
                intended[i] = (ny, nx)
            else:
                intended[i] = (y, x)
        # Robots targeting the same cell are all blocked (stay in place).
        cnt = defaultdict(int)
        for t in intended.values():
            cnt[t] += 1
        new = list(robots)
        for i, t in intended.items():
            new[i] = robots[i] if cnt[t] > 1 else t
        yield tuple(new)


def shelter_distance(grid, shelters, walk):
    """Multi-source BFS distance from every cell to the nearest shelter."""
    dist = {}
    q = deque()
    for s in shelters:
        dist[s] = 0
        q.append(s)
    while q:
        y, x = q.popleft()
        nd = dist[(y, x)] + 1
        for dy, dx in DIRS:
            ny, nx = y + dy, x + dx
            if (ny, nx) in walk and (ny, nx) not in dist:
                dist[(ny, nx)] = nd
                q.append((ny, nx))
    return dist


def min_instructions(grid, robots, shelters, walk, cap=20_000_000):
    start = tuple(sorted(robots))
    goal = frozenset(shelters)
    if frozenset(start) == goal:
        return 0
    dist = shelter_distance(grid, shelters, walk)
    h_start = max(dist[r] for r in start)
    heap = [(h_start, 0, start)]
    best_g = {start: 0}
    count = 1
    while heap:
        _, g, st = heapq.heappop(heap)
        if frozenset(st) == goal:
            return g
        for ns in successors(grid, walk, st):
            nst = frozenset(ns)
            if nst == goal:
                return g + 1
            ng = g + 1
            if nst not in best_g or ng < best_g[nst]:
                best_g[nst] = ng
                count += 1
                if count > cap:
                    raise RuntimeError("state cap exceeded")
                h = max(dist[r] for r in nst)
                heapq.heappush(heap, (ng + h, ng, nst))
    raise RuntimeError("no solution found")


def solve(text):
    regions = [r for r in text.strip().split("\n\n")]
    total = 1
    for region in regions:
        grid, robots, shelters, walk = parse_region(region)
        total *= min_instructions(grid, robots, shelters, walk)
    return total


if __name__ == "__main__":
    example = """\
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
    result = solve(example)
    assert result == 21 * 16 * 34, f"example failed: got {result}"
    print("example ok:", result)

    input_path = os.path.join(
        os.path.dirname(__file__), "..", "..", "..",
        "inputs", "day10", "puzzle_input.txt")
    with open(input_path) as f:
        print(solve(f.read()))
