from array import array
from collections import deque
from heapq import heappop, heappush
from itertools import combinations, product
from math import prod
from pathlib import Path
from typing import NamedTuple

INPUT = Path(__file__).resolve().parents[3] / "inputs/day10/puzzle_input.txt"
DELTAS = ((1, 0), (-1, 0), (0, 1), (0, -1))
Point = tuple[int, int]


def parse(text: str) -> list[list[str]]:
    regions = []
    rows = []
    for line in text.splitlines():
        if line.strip():
            rows.append(line)
        elif rows:
            regions.append(rows)
            rows = []
    if rows:
        regions.append(rows)
    return regions


def distances(start: Point, paths: set[Point]) -> dict[Point, int]:
    steps = {start: 0}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in DELTAS:
            neighbor = x + dx, y + dy
            if neighbor in paths and neighbor not in steps:
                steps[neighbor] = steps[x, y] + 1
                queue.append(neighbor)
    return steps


def minimum_instructions(rows: list[str]) -> int:
    tiles = {
        (x, y): tile
        for y, row in enumerate(rows)
        for x, tile in enumerate(row)
        if tile in ".@S"
    }
    paths = set(tiles)
    robots = [point for point, tile in tiles.items() if tile == "@"]
    shelters = [point for point, tile in tiles.items() if tile == "S"]

    # Every legal sequence induces a matching from starts to final shelters.
    # Conversely, view the shortest routes of a matching as a flow. Its net
    # outflow at each tile equals current occupancy minus target occupancy.
    # While these occupancies differ, some positive-flow path connects an
    # occupied surplus tile to an empty deficit tile. Move across the first
    # occupied-to-empty edge of that path and subtract one unit of edge flow.
    # Thus the matching cost is achievable even when routes share tiles.
    costs = {0: 0}
    for robot in robots:
        steps = distances(robot, paths)
        choices = [
            (1 << i, steps[point])
            for i, point in enumerate(shelters)
            if point in steps
        ]
        updated = {}
        for used, cost in costs.items():
            for bit, length in choices:
                if not used & bit:
                    mask = used | bit
                    total = cost + length
                    if mask not in updated or total < updated[mask]:
                        updated[mask] = total
        costs = updated
    if not costs:
        raise ValueError("No assignment puts every robot in a shelter")
    return min(costs.values())


def part1(regions: list[list[str]]) -> int:
    return prod(map(minimum_instructions, regions))


class RobotMap(NamedTuple):
    moves: tuple[tuple[int, ...], ...]
    shelter: int


def robot_maps(rows: list[str]) -> list[RobotMap]:
    tiles = {
        (x, y): tile
        for y, row in enumerate(rows)
        for x, tile in enumerate(row)
        if tile in ".@S"
    }
    maps = []
    for start, tile in tiles.items():
        if tile != "@":
            continue
        # Every region in the input has one robot and one shelter per
        # connected robot area, so each robot can move independently.
        points = list(distances(start, tiles))
        shelters = [p for p in points if tiles[p] == "S"]
        if len(shelters) != 1 or any(tiles[p] == "@" for p in points[1:]):
            raise ValueError("Broadcast solver requires separate robot areas")
        index = {point: i for i, point in enumerate(points)}
        moves = tuple(
            tuple(index.get((x + dx, y + dy), i) for dx, dy in DELTAS)
            for i, (x, y) in enumerate(points)
        )
        maps.append(RobotMap(moves, index[shelters[0]]))
    # Identical maps starting at the same local position respond identically.
    return list(dict.fromkeys(maps))


def reverse_distances(robots: list[RobotMap], *, stop_at_start: bool = False) -> array:
    """Minimum broadcasts to the joint goal, indexed by mixed radix position."""
    tables = []
    size = 1
    goal = 0
    for robot in robots:
        count = len(robot.moves)
        incoming = [[[] for _ in DELTAS] for _ in range(count)]
        for tile, destinations in enumerate(robot.moves):
            for direction, dest in enumerate(destinations):
                incoming[dest][direction].append(tile * size)
        tables.append((size, count, incoming))
        goal += robot.shelter * size
        size *= count

    remaining = array("i", [-1]) * size
    remaining[goal] = 0
    queue = deque([goal])
    while queue:
        state = queue.popleft()
        if stop_at_start and state == 0:
            break
        length = remaining[state] + 1
        incoming = [table[state // stride % count] for stride, count, table in tables]
        for same_direction in zip(*incoming):
            for predecessors in product(*same_direction):
                previous = sum(predecessors)
                if remaining[previous] == -1:
                    remaining[previous] = length
                    queue.append(previous)
    return remaining


def minimum_broadcasts(rows: list[str]) -> int:
    robots = robot_maps(rows)
    if prod(len(robot.moves) for robot in robots) <= 2_500_000:
        answer = reverse_distances(robots, stop_at_start=True)[0]
        if answer == -1:
            raise ValueError("No broadcast sequence reaches all shelters")
        return answer

    # A solution for all robots must solve every triple. Exact distances for
    # projected states are lower bounds for A* on the full state.
    patterns = []
    for i, j, k in combinations(range(len(robots)), 3):
        a, b, c = robots[i], robots[j], robots[k]
        remaining = reverse_distances([a, b, c])
        if remaining[0] == -1:
            raise ValueError("No broadcast sequence reaches all shelters")
        patterns.append((i, j, k, len(a.moves), len(a.moves) * len(b.moves), remaining))
    patterns.sort(key=lambda pattern: pattern[-1][0], reverse=True)
    selected = patterns[:12]
    covered = {i for pattern in selected for i in pattern[:3]}
    for pattern in patterns[12:]:
        if not covered.issuperset(pattern[:3]):
            selected.append(pattern)
            covered.update(pattern[:3])

    def lower_bound(state: tuple[int, ...]) -> int:
        estimate = 0
        for i, j, k, stride_j, stride_k, remaining in selected:
            length = remaining[state[i] + stride_j * state[j] + stride_k * state[k]]
            if length == -1:
                return -1
            estimate = max(estimate, length)
        return estimate

    start = (0,) * len(robots)
    goal = tuple(robot.shelter for robot in robots)
    moves = [robot.moves for robot in robots]
    best = {start: 0}
    queue = [(lower_bound(start), 0, start)]
    while queue:
        _, negative_length, state = heappop(queue)
        length = -negative_length
        if length != best[state]:
            continue
        if state == goal:
            return length
        next_length = length + 1
        for following in zip(*(table[tile] for table, tile in zip(moves, state))):
            if next_length >= best.get(following, float("inf")):
                continue
            estimate = lower_bound(following)
            if estimate != -1:
                best[following] = next_length
                heappush(queue, (next_length + estimate, -next_length, following))
    raise ValueError("No broadcast sequence reaches all shelters")


def part2(regions: list[list[str]]) -> int:
    return prod(map(minimum_broadcasts, regions))


if __name__ == "__main__":
    regions = parse(INPUT.read_text())
    print(f"Part One: {part1(regions)}")
    print(f"Part Two: {part2(regions)}")
