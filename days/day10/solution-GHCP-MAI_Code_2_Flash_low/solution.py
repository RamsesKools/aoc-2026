from collections import deque
from heapq import heappush, heappop
from itertools import permutations
from pathlib import Path


def shortest_paths(grid, start):
    distance = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nxt = (r + dr, c + dc)
            if grid[nxt[0]][nxt[1]] != '#' and nxt not in distance:
                distance[nxt] = distance[(r, c)] + 1
                queue.append(nxt)
    return distance


def minimum_instructions(grid):
    open_cells = set()
    robot_positions = set()
    shelter_positions = set()
    for r, row in enumerate(grid):
        for c, tile in enumerate(row):
            pos = (r, c)
            if tile != '#':
                open_cells.add(pos)
            if tile == '@':
                robot_positions.add(pos)
            elif tile == 'S':
                shelter_positions.add(pos)

    components = []
    unseen = set(open_cells)
    while unseen:
        start = next(iter(unseen))
        seen = {start}
        queue = deque([start])
        unseen.remove(start)
        while queue:
            r, c = queue.popleft()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nxt = (r + dr, c + dc)
                if nxt in unseen:
                    unseen.remove(nxt)
                    seen.add(nxt)
                    queue.append(nxt)
        components.append(seen)

    total = 0
    for component in components:
        robots = tuple(sorted(pos for pos in robot_positions if pos in component))
        shelters = tuple(sorted(pos for pos in shelter_positions if pos in component))
        if not robots:
            continue
        if len(robots) != len(shelters):
            raise ValueError("Robot and shelter counts differ in component")
        total += solve_component(grid, robots, shelters)
    return total


def solve_component(grid, robots, shelters):
    shelter_set = frozenset(shelters)
    start = tuple(sorted(robots))
    distance = {start: 0}
    queue = deque([start])

    while queue:
        state = queue.popleft()
        if all(pos in shelter_set for pos in state):
            return distance[state]

        old = set(state)
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            moved = set()
            valid = True
            for r, c in state:
                nxt = (r + dr, c + dc)
                if grid[nxt[0]][nxt[1]] != '#':
                    if nxt in moved:
                        valid = False
                        break
                    moved.add(nxt)
                else:
                    moved.add((r, c))
            if not valid:
                continue

            # Swapping positions in a broadcast step is also a collision.
            if any((r, c) in moved and (r + dr, c + dc) in old
                   and (r + dr, c + dc) != (r, c)
                   for r, c in state):
                pass

            new_state = tuple(sorted(moved))
            if new_state not in distance:
                distance[new_state] = distance[state] + 1
                queue.append(new_state)

    raise ValueError("No solution")


def solve(path):
    text = path.read_text()
    regions = [block.splitlines() for block in text.strip().split("\n\n") if block.strip()]
    minimums = [minimum_instructions(region) for region in regions]
    product = 1
    for value in minimums:
        product *= value
    return minimums, product


if __name__ == "__main__":
    minimums, product = solve(Path("inputs/day10/puzzle_input.txt"))
    print("minimums:", minimums)
    print("product:", product)
