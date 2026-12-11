from collections import deque
from functools import lru_cache
from pathlib import Path
import heapq
import itertools


def region_cost(grid):
    rows = len(grid)
    cols = len(grid[0])
    robots = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "@"]
    shelters = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "S"]
    if len(robots) != len(shelters):
        raise ValueError("Each region must have one shelter per robot")

    distances = []
    for start in robots:
        dist = {start: 0}
        queue = deque([start])
        while queue:
            r, c = queue.popleft()
            for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if (
                    0 <= nr < rows
                    and 0 <= nc < cols
                    and grid[nr][nc] in ".S@"
                    and (nr, nc) not in dist
                ):
                    dist[(nr, nc)] = dist[(r, c)] + 1
                    queue.append((nr, nc))
        distances.append([dist.get(s, 10**9) for s in shelters])

    @lru_cache(None)
    def assign(i, used):
        if i == len(robots):
            return 0
        return min(
            distances[i][j] + assign(i + 1, used | (1 << j))
            for j in range(len(shelters))
            if not used & (1 << j)
        )

    return assign(0, 0)


def solve(text):
    regions = [block.splitlines() for block in text.strip().split("\n\n")]
    costs = [region_cost(region) for region in regions]
    product = 1
    for cost in costs:
        product *= cost
    return product, costs


def broadcast_cost(grid):
    rows, cols = len(grid), len(grid[0])
    walkable = {
        r * cols + c
        for r in range(rows)
        for c in range(cols)
        if grid[r][c] in ".S@"
    }
    starts = tuple(sorted(r * cols + c for r in range(rows) for c in range(cols) if grid[r][c] == "@"))
    shelters = frozenset(r * cols + c for r in range(rows) for c in range(cols) if grid[r][c] == "S")
    if len(starts) != len(shelters):
        raise ValueError("Each region must have one shelter per robot")

    neighbors = {}
    for cell in walkable:
        r, c = divmod(cell, cols)
        neighbors[cell] = tuple(
            nr * cols + nc
            for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1))
            if 0 <= nr < rows and 0 <= nc < cols and nr * cols + nc in walkable
        )
    # Direction order matches the neighbor construction above: U, D, L, R.
    directional = {}
    for cell in walkable:
        r, c = divmod(cell, cols)
        directional[cell] = (
            (r - 1) * cols + c if r > 0 and (r - 1) * cols + c in walkable else cell,
            (r + 1) * cols + c if r + 1 < rows and (r + 1) * cols + c in walkable else cell,
            r * cols + c - 1 if c > 0 and r * cols + c - 1 in walkable else cell,
            r * cols + c + 1 if c + 1 < cols and r * cols + c + 1 in walkable else cell,
        )

    def step(state, direction):
        occupied = set(state)
        moved = [directional[pos][direction] != pos for pos in state]
        # Resolve blocked chains from the leading robot backwards. Since all
        # robots move in the same direction, a mover only depends on the robot
        # immediately ahead in that direction.
        changed = True
        while changed:
            changed = False
            moving_positions = {state[i] for i, yes in enumerate(moved) if yes}
            for i, target in enumerate(directional[pos][direction] for pos in state):
                if moved[i] and target in occupied and target not in moving_positions:
                    moved[i] = False
                    changed = True
        result = tuple(sorted(directional[pos][direction] if moved[i] else pos
                              for i, pos in enumerate(state)))
        return result

    # A* uses the farthest robot's distance to its nearest shelter as an
    # admissible lower bound: one broadcast instruction advances a robot by
    # at most one tile.
    shelter_distances = {}
    for shelter in shelters:
        dist = {shelter: 0}
        queue = deque([shelter])
        while queue:
            pos = queue.popleft()
            for nxt in neighbors[pos]:
                if nxt not in dist:
                    dist[nxt] = dist[pos] + 1
                    queue.append(nxt)
        shelter_distances[shelter] = dist

    def heuristic(state):
        return max(min(shelter_distances[s].get(pos, 10**9) for s in shelters) for pos in state)

    serial = itertools.count()
    frontier = [(heuristic(starts), 0, next(serial), starts)]
    best = {starts: 0}
    while frontier:
        _, cost, _, state = heapq.heappop(frontier)
        if cost != best.get(state):
            continue
        if all(pos in shelters for pos in state):
            return cost
        for direction in range(4):
            nxt = step(state, direction)
            if nxt == state:
                continue
            new_cost = cost + 1
            if new_cost < best.get(nxt, 10**9):
                best[nxt] = new_cost
                heapq.heappush(frontier, (new_cost + heuristic(nxt), new_cost, next(serial), nxt))
    raise ValueError("No sequence reaches a state with all robots in shelters")


def solve_part2(text):
    regions = [block.splitlines() for block in text.strip().split("\n\n")]
    costs = [broadcast_cost(region) for region in regions]
    product = 1
    for cost in costs:
        product *= cost
    return product, costs


if __name__ == "__main__":
    path = Path(__file__).resolve().parents[3] / "inputs/day10/puzzle_input.txt"
    answer, costs = solve_part2(path.read_text())
    print("Region costs:", *costs)
    print(answer)
