"""Day 10: Icy Expanse, parts 1 and 2.

Part 1 (each robot is moved on its own):
  For each region, BFS from every robot over non-crystal tiles gives the move
  count to every shelter. The minimum-cost one-to-one assignment of robots to
  shelters (Hungarian algorithm) is that region's answer. The answer is the
  product of the per-region minimums.

Part 2 (broadcast mode: one instruction moves every robot in the region):
  Search over joint robot positions for the fewest instructions after which
  every robot is on a shelter at the same time.
  - If every robot is alone in its own connected area, no robot can ever
    block or meet another, so robots are searched independently. A* runs on
    tuples of per-robot positions. Its heuristic is the exact shortest
    distance to the goal for every pair and triple of robots (backward BFS
    on the small sub-product), which never overestimates and is consistent,
    so the first goal state popped is optimal.
  - Otherwise, a plain BFS over sets of grid positions is used.

Usage:
  uv run python days/day10/solution-CC-Haiku_5_5_high/solution.py            # real input
  uv run python days/day10/solution-CC-Haiku_5_5_high/solution.py --sample   # check examples
"""

import heapq
import itertools
import sys
from collections import deque
from pathlib import Path

UNREACHABLE = 10**12
INF = float("inf")

DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))  # up, down, left, right
LETTERS = "UDLR"

SAMPLE_REGIONS = [
    [
        "###################",
        "#@#...#@....#@....#",
        "#.#.#.#.###.#.#####",
        "#...#.#.#.#.#.#...#",
        "#.#####.#.#.#.#.#.#",
        "#....S#...#S#...#S#",
        "###################",
    ],
    [
        "#########################",
        "#@..#.#@....#@..#.#@....#",
        "#.###.#.#####.#.#.#####.#",
        "#.....#.#...#.#.#.#.#...#",
        "#####.#.#.###.###.#.#.###",
        "#....S#....S#....S#....S#",
        "#########################",
    ],
    [
        "#########################",
        "#@..#...#@....#.#@......#",
        "#.#.#.#.#.#####.#.#.#####",
        "#.#...#.#.#.....#.#.....#",
        "#.#######.#.###.#.#####.#",
        "#...#...#.#...#.#.#...#.#",
        "#.#.#.###.###.#.#.###.#.#",
        "#.#....S#.....#S#...#..S#",
        "#########################",
    ],
]
SAMPLE_EXPECTED = [28, 36, 48]
SAMPLE_PRODUCT = 48384
SAMPLE_PART2_EXPECTED = [21, 16, 34]
SAMPLE_PART2_PRODUCT = 11424


def parse_regions(text):
    """Split the input into regions separated by blank lines."""
    regions = []
    current = []
    for line in text.splitlines():
        if line.strip() == "":
            if current:
                regions.append(current)
                current = []
        else:
            current.append(line.rstrip())
    if current:
        regions.append(current)
    return regions


def find_tiles(grid, symbol):
    return [
        (r, c)
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch == symbol
    ]


def bfs_distances(grid, start):
    """Shortest move counts from start to every reachable non-crystal tile."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in DIRECTIONS:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < len(grid) and 0 <= nc < len(grid[nr])):
                continue
            if grid[nr][nc] == "#" or (nr, nc) in dist:
                continue
            dist[(nr, nc)] = dist[(r, c)] + 1
            queue.append((nr, nc))
    return dist


def component_of(region, start):
    """All tiles reachable from start (ignores other robots)."""
    return set(bfs_distances(region, start))


def min_cost_assignment(cost):
    """Hungarian algorithm for a square cost matrix. Returns the minimum total cost."""
    n = len(cost)
    inf = float("inf")
    u = [0] * (n + 1)
    v = [0] * (n + 1)
    p = [0] * (n + 1)  # p[j] = row assigned to column j (1-indexed)
    way = [0] * (n + 1)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [inf] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = inf
            j1 = 0
            for j in range(1, n + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j] = cur
                        way[j] = j0
                    if minv[j] < delta:
                        delta = minv[j]
                        j1 = j
            for j in range(n + 1):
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
    return sum(cost[p[j] - 1][j - 1] for j in range(1, n + 1))


def region_min_moves(region):
    """Part 1: minimum total moves when each robot is moved on its own."""
    robots = find_tiles(region, "@")
    shelters = find_tiles(region, "S")
    if len(robots) != len(shelters):
        raise ValueError(
            f"robots ({len(robots)}) and shelters ({len(shelters)}) differ in count"
        )
    if not robots:
        return 0

    cost = []
    for robot in robots:
        dist = bfs_distances(region, robot)
        cost.append([dist.get(shelter, UNREACHABLE) for shelter in shelters])

    total = min_cost_assignment(cost)
    if total >= UNREACHABLE:
        raise ValueError("some robot cannot reach a shelter")
    return total


# ---------------------------------------------------------------- part 2


def broadcast_min_instructions(region):
    """Part 2: fewest broadcast instructions until every robot is in a shelter at once.

    Returns (count, word), where word is the instruction string (U/D/L/R).
    One instruction moves every robot one tile in that direction, if it can
    (not into crystal, not into a tile another robot is standing on).
    """
    robots = find_tiles(region, "@")
    shelters = find_tiles(region, "S")
    if len(robots) != len(shelters):
        raise ValueError(
            f"robots ({len(robots)}) and shelters ({len(shelters)}) differ in count"
        )
    if not robots:
        return 0, ""

    components = [component_of(region, robot) for robot in robots]
    independent = all(
        sum(1 for other in robots if other in comp) == 1 for comp in components
    )
    if independent:
        return _broadcast_independent(robots, shelters, components)
    return _broadcast_joint(region, robots, shelters)


def _trace(parent, goal):
    """Rebuild (count, word) from a parent map of state -> (previous state, direction)."""
    letters = []
    state = goal
    while parent[state] is not None:
        state, d = parent[state]
        letters.append(LETTERS[d])
    letters.reverse()
    return len(letters), "".join(letters)


def _broadcast_independent(robots, shelters, components):
    shelter_set = set(shelters)
    n = len(robots)

    # Local tables: table[i][d][k] = local index after direction d;
    # inverse[i][d][k] = all local indices that direction d maps to k.
    tables, inverse, goals = [], [], []
    starts = []
    for robot, comp in zip(robots, components):
        tiles = sorted(comp)
        index = {tile: k for k, tile in enumerate(tiles)}
        table = []
        inv = []
        for dr, dc in DIRECTIONS:
            row = [
                index[(t[0] + dr, t[1] + dc)] if (t[0] + dr, t[1] + dc) in index else index[t]
                for t in tiles
            ]
            table.append(row)
            back = [[] for _ in tiles]
            for k, target in enumerate(row):
                back[target].append(k)
            inv.append(back)
        tables.append(table)
        inverse.append(inv)
        goals.append({index[t] for t in tiles if t in shelter_set})
        starts.append(index[robot])
    start = tuple(starts)

    def is_goal(state):
        return all(state[i] in goals[i] for i in range(n))

    if is_goal(start):
        return 0, ""

    heuristics = _heuristic_tables(tables, inverse, goals)

    def h(state):
        best = 0
        for subset, dist in heuristics:
            value = dist.get(tuple(state[i] for i in subset), INF)
            if value > best:
                best = value
                if best == INF:
                    return INF
        return best

    best_g = {start: 0}
    parent = {start: None}
    heap = [(h(start), 0, start)]
    while heap:
        _, g, state = heapq.heappop(heap)
        if g != best_g[state]:
            continue
        if is_goal(state):
            return _trace(parent, state)
        for d in range(len(DIRECTIONS)):
            nxt = tuple(tables[i][d][state[i]] for i in range(n))
            ng = g + 1
            if ng < best_g.get(nxt, INF):
                hv = h(nxt)
                if hv == INF:
                    continue
                best_g[nxt] = ng
                parent[nxt] = (state, d)
                heapq.heappush(heap, (ng + hv, ng, nxt))
    raise ValueError("no sequence of instructions puts every robot in a shelter")


def _heuristic_tables(tables, inverse, goals, max_subset=3, max_product=2_000_000):
    """Exact distance-to-goal tables for all robot subsets of size <= max_subset.

    Each table is keyed by the local positions of the subset's robots. Subsets
    whose joint state space is too large are skipped (the heuristic stays valid).
    """
    n = len(tables)
    result = []
    for size in range(1, min(max_subset, n) + 1):
        for subset in itertools.combinations(range(n), size):
            product_size = 1
            for i in subset:
                product_size *= len(tables[i][0])
            if size > 1 and product_size > max_product:
                continue
            result.append((subset, _subset_distances(tables, inverse, goals, subset)))
    return result


def _subset_distances(tables, inverse, goals, subset):
    """Backward BFS from the goal states of the subset's robots."""
    dist = {}
    frontier = []
    for goal in itertools.product(*[sorted(goals[i]) for i in subset]):
        dist[goal] = 0
        frontier.append(goal)
    depth = 0
    while frontier:
        depth += 1
        next_frontier = []
        for y in frontier:
            for d in range(len(DIRECTIONS)):
                choices = [inverse[i][d][y[k]] for k, i in enumerate(subset)]
                for x in itertools.product(*choices):
                    if x not in dist:
                        dist[x] = depth
                        next_frontier.append(x)
        frontier = next_frontier
    return dist


def _broadcast_joint(region, robots, shelters):
    """General case: BFS over sets of robot positions on the grid.

    An instruction moves a robot if the target tile is not crystal and no robot
    is standing on it at that moment.
    """
    shelter_set = frozenset(shelters)
    start = frozenset(robots)
    if start == shelter_set:
        return 0, ""

    def passable(tile):
        r, c = tile
        return 0 <= r < len(region) and 0 <= c < len(region[r]) and region[r][c] != "#"

    parent = {start: None}
    frontier = [start]
    while frontier:
        next_frontier = []
        for state in frontier:
            for d, (dr, dc) in enumerate(DIRECTIONS):
                new_positions = set()
                for r, c in state:
                    target = (r + dr, c + dc)
                    if passable(target) and target not in state:
                        new_positions.add(target)
                    else:
                        new_positions.add((r, c))
                nxt = frozenset(new_positions)
                if nxt in parent:
                    continue
                parent[nxt] = (state, d)
                if nxt == shelter_set:
                    return _trace(parent, nxt)
                next_frontier.append(nxt)
        frontier = next_frontier
    raise ValueError("no sequence of instructions puts every robot in a shelter")


def replay_word(region, word):
    """Apply a broadcast word to the grid. Returns the step at which every robot
    first sits on a shelter, or None if that never happens."""
    shelters = set(find_tiles(region, "S"))
    positions = set(find_tiles(region, "@"))
    if positions == shelters:
        return 0

    def passable(tile):
        r, c = tile
        return 0 <= r < len(region) and 0 <= c < len(region[r]) and region[r][c] != "#"

    for step, letter in enumerate(word, 1):
        dr, dc = DIRECTIONS[LETTERS.index(letter)]
        new_positions = set()
        for r, c in positions:
            target = (r + dr, c + dc)
            if passable(target) and target not in positions:
                new_positions.add(target)
            else:
                new_positions.add((r, c))
        positions = new_positions
        if positions == shelters:
            return step
    return None


# ---------------------------------------------------------------- checks and main


def self_check():
    per_region = [region_min_moves(region) for region in SAMPLE_REGIONS]
    product = 1
    for value in per_region:
        product *= value
    print(f"sample part 1 per-region: {per_region} (expected {SAMPLE_EXPECTED})")
    print(f"sample part 1 product: {product} (expected {SAMPLE_PRODUCT})")
    assert per_region == SAMPLE_EXPECTED, per_region
    assert product == SAMPLE_PRODUCT, product

    results = [broadcast_min_instructions(region) for region in SAMPLE_REGIONS]
    counts = [count for count, _ in results]
    product2 = 1
    for value in counts:
        product2 *= value
    print(f"sample part 2 per-region: {counts} (expected {SAMPLE_PART2_EXPECTED})")
    print(f"sample part 2 product: {product2} (expected {SAMPLE_PART2_PRODUCT})")
    assert counts == SAMPLE_PART2_EXPECTED, counts
    assert product2 == SAMPLE_PART2_PRODUCT, product2
    for region, (count, word) in zip(SAMPLE_REGIONS, results):
        assert replay_word(region, word) == count, (count, word)
    print("sample OK")


def main(argv):
    if "--sample" in argv:
        self_check()
        return

    default_input = (
        Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
    )
    path = Path(argv[1]) if len(argv) > 1 and not argv[1].startswith("--") else default_input
    regions = parse_regions(path.read_text())

    # Part 1
    per_region, product = solve(path.read_text())
    print(f"part 1 per-region minimums: {per_region}")
    print(f"part 1 answer: {product}")

    # Part 2
    counts = []
    for region in regions:
        count, word = broadcast_min_instructions(region)
        replayed = replay_word(region, word)
        if replayed != count:
            raise RuntimeError(f"word check failed: count={count} replayed={replayed}")
        counts.append(count)
    product2 = 1
    for value in counts:
        product2 *= value
    print(f"part 2 per-region minimums: {counts}")
    print(f"part 2 answer: {product2}")


def solve(text):
    """Part 1: return the per-region minimums and their product."""
    per_region = [region_min_moves(region) for region in parse_regions(text)]
    product = 1
    for value in per_region:
        product *= value
    return per_region, product


if __name__ == "__main__":
    main(sys.argv)
