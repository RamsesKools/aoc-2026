from collections import deque
from functools import cache
from heapq import heappop, heappush
from itertools import combinations, product
from math import prod
from pathlib import Path


Point = tuple[int, int]
Region = dict[Point, str]


def parse_regions(text: str) -> list[Region]:
    return [
        {
            (r, c): tile
            for r, row in enumerate(block.splitlines())
            for c, tile in enumerate(row)
            if tile in '.@S'
        }
        for block in text.strip().split('\n\n')
    ]


def neighbors(point: Point) -> tuple[Point, Point, Point, Point]:
    r, c = point
    return (r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)


def distances(region: Region, start: Point) -> dict[Point, int]:
    result = {start: 0}
    queue = deque([start])
    while queue:
        point = queue.popleft()
        for step in neighbors(point):
            if step in region and step not in result:
                result[step] = result[point] + 1
                queue.append(step)
    return result


def min_assignment(costs: list[list[int]]) -> int:
    # Match each robot with a distinct shelter in its connected area.
    @cache
    def assign(robot: int, used: int) -> int:
        if robot == len(costs):
            return 0
        return min(
            distance + assign(robot + 1, used | (1 << shelter))
            for shelter, distance in enumerate(costs[robot])
            if not used & (1 << shelter)
        )

    return assign(0, 0)


def min_instructions(region: Region) -> int:
    # The cheapest matching is a lower bound. It is also achievable: view
    # its routes as edge flows, cancel cycles, and take a remaining path
    # from a surplus robot to an empty destination. An occupied-to-empty
    # edge on this path is a legal move, and using it preserves the balance
    # of the remaining flow. Repeat until all robots are sheltered.
    remaining = {point for point, tile in region.items() if tile == '@'}
    total = 0
    while remaining:
        first = remaining.pop()
        reachable = distances(region, first)
        robots = remaining.intersection(reachable)
        remaining.difference_update(robots)
        shelters = [point for point in reachable if region[point] == 'S']
        if len(shelters) < len(robots) + 1:
            raise ValueError('Not enough reachable shelters for all robots')
        costs = [[reachable[s] for s in shelters]]
        for robot in robots:
            reachable = distances(region, robot)
            costs.append([reachable[s] for s in shelters])
        total += min_assignment(costs)
    return total


def part1(regions: list[Region]) -> int:
    return prod(map(min_instructions, regions))


Moves = list[tuple[int, int, int, int]]
ReverseMoves = list[list[list[int]]]
State = tuple[int, ...]


def robot_mazes(region: Region) -> tuple[list[Moves], State]:
    mazes = []
    shelters = []
    for start, tile in region.items():
        if tile != '@':
            continue
        reachable = distances(region, start)
        if any(p != start and region[p] == '@' for p in reachable):
            raise ValueError('Broadcast solver requires separate robot mazes')
        ids = {p: i for i, p in enumerate(reachable)}
        shelter, = (i for p, i in ids.items() if region[p] == 'S')
        shelters.append(shelter)
        # A blocked instruction is a self-loop, even at the shelter.
        mazes.append([tuple(ids.get(q, i) for q in neighbors(p)) for p, i in ids.items()])
    return mazes, tuple(shelters)


def reverse_moves(maze: Moves) -> ReverseMoves:
    previous = [[[] for _ in range(4)] for _ in maze]
    for p, moves in enumerate(maze):
        for direction, q in enumerate(moves):
            previous[q][direction].append(p)
    return previous


def projected_distances(
    reverses: list[ReverseMoves], goals: State
) -> tuple[list[int], list[int]]:
    """BFS distances to the goal when only the selected robots matter."""
    sizes = [len(reverse) for reverse in reverses]
    strides = [prod(sizes[i + 1:]) for i in range(len(sizes))]

    def index(state: State) -> int:
        return sum(p * stride for p, stride in zip(state, strides))

    result = [-1] * prod(sizes)
    result[index(goals)] = 0
    queue = deque([(goals, 0)])
    while queue:
        state, steps = queue.popleft()
        for direction in range(4):
            predecessors = (reverse[p][direction] for reverse, p in zip(reverses, state))
            for previous in product(*predecessors):
                k = index(previous)
                if result[k] < 0:
                    result[k] = steps + 1
                    queue.append((previous, steps + 1))
    return strides, result


def broadcast_instructions(region: Region) -> int:
    mazes, goals = robot_mazes(region)
    reverses = list(map(reverse_moves, mazes))
    n = len(mazes)
    singles = [projected_distances([rev], (g,))[1] for rev, g in zip(reverses, goals)]
    # Pair distances strengthen the A* bound without searching the entire
    # joint space. With two robots, a pair table would itself be that space.
    pairs = []
    if n > 2:
        for i, j in combinations(range(n), 2):
            (stride, _), table = projected_distances(
                [reverses[i], reverses[j]], (goals[i], goals[j])
            )
            pairs.append((i, j, stride, table))

    def estimate(state: State) -> int:
        # Every solution must simultaneously solve each projection, so
        # their maximum is a lower bound (but their sum need not be).
        lower = max((dist[p] for dist, p in zip(singles, state)), default=0)
        for i, j, stride, table in pairs:
            bound = table[state[i] * stride + state[j]]
            if bound < 0:
                return -1
            lower = max(lower, bound)
        return lower

    start = (0,) * n  # Each maze was numbered starting at its robot.
    bound = estimate(start)
    if bound < 0:
        raise ValueError('No sequence shelters all robots')
    todo = [(bound, 0, start)]
    best = {start: 0}
    while todo:
        _, negative_steps, state = heappop(todo)
        steps = -negative_steps
        if steps != best[state]:
            continue
        if state == goals:
            return steps
        next_steps = steps + 1
        for next_state in zip(*(maze[p] for maze, p in zip(mazes, state))):
            if best.get(next_state, next_steps + 1) <= next_steps:
                continue
            lower = estimate(next_state)
            if lower >= 0:
                best[next_state] = next_steps
                heappush(todo, (next_steps + lower, -next_steps, next_state))
    raise ValueError('No sequence shelters all robots')


def part2(regions: list[Region]) -> int:
    return prod(map(broadcast_instructions, regions))


if __name__ == '__main__':
    regions = parse_regions(Path('inputs/day10/puzzle_input.txt').read_text())
    print(f'Part 1: {part1(regions)}')
    print(f'Part 2: {part2(regions)}')
