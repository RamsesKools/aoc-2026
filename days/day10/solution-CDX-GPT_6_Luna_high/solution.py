from __future__ import annotations

import re
import sys
from collections import deque
from functools import lru_cache
from heapq import heappop, heappush
from time import monotonic
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
COMMANDS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def parse_regions(text: str) -> list[list[str]]:
    return [region.splitlines() for region in text.strip().split("\n\n")]


def walkable_graph(grid: list[str]):
    cells = {
        (r, c)
        for r, row in enumerate(grid)
        for c, char in enumerate(row)
        if char in ".@S"
    }
    neighbors = {
        cell: [
            nxt
            for nxt in (
                (cell[0] - 1, cell[1]),
                (cell[0] + 1, cell[1]),
                (cell[0], cell[1] - 1),
                (cell[0], cell[1] + 1),
            )
            if nxt in cells
        ]
        for cell in cells
    }
    robots = [
        (r, c)
        for r, row in enumerate(grid)
        for c, char in enumerate(row)
        if char == "@"
    ]
    shelters = [
        (r, c)
        for r, row in enumerate(grid)
        for c, char in enumerate(row)
        if char == "S"
    ]
    return cells, neighbors, robots, shelters


def distances_from(source, neighbors, blocked=frozenset()):
    distances = {source: 0}
    previous = {source: None}
    queue = deque([source])
    while queue:
        cell = queue.popleft()
        for nxt in neighbors[cell]:
            if nxt in blocked or nxt in distances:
                continue
            distances[nxt] = distances[cell] + 1
            previous[nxt] = cell
            queue.append(nxt)
    return distances, previous


def minimum_assignment(robots, shelters, neighbors):
    """Minimum sum of individual path lengths, with each shelter used once."""
    distance_rows = [
        distances_from(robot, neighbors)[0] for robot in robots
    ]
    n = len(robots)

    @lru_cache(None)
    def best(i, used):
        if i == n:
            return (0, ())
        answer = (10**30, ())
        for j, shelter in enumerate(shelters):
            if used & (1 << j) or shelter not in distance_rows[i]:
                continue
            tail_cost, tail_assignment = best(i + 1, used | (1 << j))
            candidate = (distance_rows[i][shelter] + tail_cost,
                         (j,) + tail_assignment)
            if candidate[0] < answer[0]:
                answer = candidate
        return answer

    cost, assignment = best(0, 0)
    if cost == 10**30:
        raise ValueError("No complete robot-to-shelter assignment")
    return cost, assignment, distance_rows


def shortest_path(source, target, neighbors):
    distances, previous = distances_from(source, neighbors)
    if target not in distances:
        return None
    path = []
    cell = target
    while cell is not None:
        path.append(cell)
        cell = previous[cell]
    return path[::-1]


def has_collision_free_shortest_schedule(robots, shelters, assignment, neighbors):
    """Check whether selected shortest paths can be run one robot at a time."""
    paths = [
        shortest_path(robot, shelters[assignment[i]], neighbors)
        for i, robot in enumerate(robots)
    ]
    n = len(robots)
    before = [set() for _ in range(n)]

    # A robot must leave its start before another route uses that cell. A
    # robot must also pass through a shelter before its owner parks there.
    starts = {cell: i for i, cell in enumerate(robots)}
    owners = {shelters[assignment[i]]: i for i in range(n)}
    for i, path in enumerate(paths):
        for cell in path[1:]:
            if cell in starts and starts[cell] != i:
                before[i].add(starts[cell])
            if cell in owners and owners[cell] != i:
                before[owners[cell]].add(i)

    order = []
    remaining = set(range(n))
    while remaining:
        ready = [i for i in remaining if not (before[i] & remaining)]
        if not ready:
            return False
        i = min(ready)
        remaining.remove(i)
        order.append(i)

    occupied = set(robots)
    for i in order:
        path = paths[i]
        if any(cell in occupied for cell in path[1:]):
            return False
        occupied.remove(robots[i])
        occupied.add(path[-1])
    return True


def solve_region(grid):
    _, neighbors, robots, shelters = walkable_graph(grid)
    if len(robots) != len(shelters):
        raise ValueError("Each region must have one shelter per robot")
    cost, assignment, _ = minimum_assignment(robots, shelters, neighbors)
    return cost, has_collision_free_shortest_schedule(
        robots, shelters, assignment, neighbors
    )


def broadcast_minimum(grid, report=False):
    """Find the shortest broadcast sequence with an admissible A* heuristic."""
    cells, neighbors, robots, shelters = walkable_graph(grid)
    ordered_cells = sorted(cells)
    cell_id = {cell: i for i, cell in enumerate(ordered_cells)}
    cell_count = len(ordered_cells)
    if len(robots) != len(shelters):
        raise ValueError("Each region must have one shelter per robot")

    destinations = []
    for dr, dc in COMMANDS:
        destinations.append(
            [
                cell_id.get((r + dr, c + dc), -1)
                for r, c in ordered_cells
            ]
        )
    coords = ordered_cells
    move_ranks = []
    for dr, dc in COMMANDS:
        order = sorted(
            range(cell_count),
            key=lambda i: -(dr * coords[i][0] + dc * coords[i][1]),
        )
        rank = [0] * cell_count
        for position, cell in enumerate(order):
            rank[cell] = position
        move_ranks.append(rank)

    robot_ids = tuple(sorted(cell_id[robot] for robot in robots))
    shelter_ids = {cell_id[shelter] for shelter in shelters}
    robot_count = len(robot_ids)
    bits = max(1, (cell_count - 1).bit_length())
    mask = (1 << bits) - 1

    def encode(positions):
        state = 0
        for i, position in enumerate(positions):
            state |= position << (i * bits)
        return state

    def decode(state):
        return [(state >> (i * bits)) & mask for i in range(robot_count)]

    shelter_distances = []
    for shelter in shelters:
        distances, _ = distances_from(shelter, neighbors)
        shelter_distances.append(
            [distances.get(cell, 10**6) for cell in ordered_cells]
        )

    def heuristic(positions):
        nearest = [
            min(row[position] for row in shelter_distances)
            for position in positions
        ]
        return max(max(nearest), (sum(nearest) + robot_count - 1) // robot_count)

    start = encode(robot_ids)
    queue = [(heuristic(robot_ids), 0, start)]
    best_cost = {start: 0}
    expanded = 0
    started = monotonic()

    while queue:
        _, steps, state = heappop(queue)
        if best_cost.get(state) != steps:
            continue
        positions = decode(state)
        if all(position in shelter_ids for position in positions):
            return steps
        expanded += 1
        occupied_by = {position: i for i, position in enumerate(positions)}
        for command in range(4):
            moved = [False] * robot_count
            new_positions = positions.copy()
            rank = move_ranks[command]
            for cell in sorted(positions, key=rank.__getitem__):
                robot_i = occupied_by[cell]
                destination = destinations[command][cell]
                if destination < 0:
                    continue
                other_i = occupied_by.get(destination)
                if other_i is None or moved[other_i]:
                    moved[robot_i] = True
                    new_positions[robot_i] = destination
            new_positions.sort()
            next_state = encode(new_positions)
            next_cost = steps + 1
            if next_cost >= best_cost.get(next_state, 10**30):
                continue
            best_cost[next_state] = next_cost
            estimate = heuristic(new_positions)
            heappush(queue, (next_cost + estimate, next_cost, next_state))
        if report and expanded % 100_000 == 0:
            print(
                f"expanded={expanded:,}, queued={len(queue):,}, "
                f"seen={len(best_cost):,}, elapsed={monotonic() - started:.1f}s",
                file=sys.stderr,
                flush=True,
            )

    raise ValueError("No broadcast instruction sequence reaches all shelters")


def example_regions():
    markdown = (Path(__file__).resolve().parents[1] / "part1.md").read_text()
    match = re.search(r"```text\n(.*?)\n```", markdown, flags=re.DOTALL)
    if not match:
        raise ValueError("Could not find the example map in part1.md")
    return parse_regions(match.group(1))


def main():
    option = sys.argv[1] if len(sys.argv) > 1 else "--part2"
    if option == "--example":
        regions = example_regions()
        costs = [broadcast_minimum(region) for region in regions]
        expected = [21, 16, 34]
        if costs != expected:
            raise AssertionError(f"Part Two example values were {costs}, expected {expected}")
        print("*".join(map(str, costs)), "=", __import__("math").prod(costs))
        return
    if option == "--part1":
        input_path = ROOT / "inputs/day10/puzzle_input.txt"
        regions = parse_regions(input_path.read_text())
        results = [solve_region(region) for region in regions]
        costs = [cost for cost, _ in results]
        if not all(schedulable for _, schedulable in results):
            raise AssertionError("A minimum-distance assignment needs non-shortest routing")
        print("*".join(map(str, costs)), "=", __import__("math").prod(costs))
        return
    if option != "--part2":
        if option != "--region" or len(sys.argv) != 3:
            raise ValueError("Usage: solution.py [--part1|--part2|--example|--region N]")
    input_path = ROOT / "inputs/day10/puzzle_input.txt"
    regions = parse_regions(input_path.read_text())
    if option == "--region":
        region_index = int(sys.argv[2]) - 1
        cost = broadcast_minimum(regions[region_index], report=True)
        print(cost)
        return
    costs = [
        broadcast_minimum(region, report=True) for region in regions
    ]
    print("*".join(map(str, costs)), "=", __import__("math").prod(costs))


if __name__ == "__main__":
    main()
