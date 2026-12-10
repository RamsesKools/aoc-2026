from functools import lru_cache
from heapq import heappop, heappush
from math import inf
from pathlib import Path

DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def parse_regions(text: str) -> list[list[str]]:
    regions = []
    current = []
    for line in text.splitlines():
        if line.strip():
            current.append(line)
        elif current:
            regions.append(current)
            current = []
    if current:
        regions.append(current)
    return regions


def minimum_broadcast_instructions(region: list[str]) -> int:
    width = len(region[0])
    open_cells = set()
    start = []
    shelters = []

    for row, line in enumerate(region):
        if len(line) != width:
            raise ValueError("Region rows have inconsistent widths")
        for col, char in enumerate(line):
            position = (row, col)
            if char != '#':
                open_cells.add(position)
            if char == '@':
                start.append(position)
            elif char == 'S':
                shelters.append(position)

    if len(start) != len(shelters):
        raise ValueError("Region must contain equal numbers of robots and shelters")

    start = tuple(sorted(start))
    shelters = tuple(sorted(shelters))

    shelter_distances = []
    for shelter in shelters:
        distances = {shelter: 0}
        queue = [shelter]
        for position in queue:
            row, col = position
            next_distance = distances[position] + 1
            for dr, dc in DIRECTIONS:
                neighbor = (row + dr, col + dc)
                if neighbor in open_cells and neighbor not in distances:
                    distances[neighbor] = next_distance
                    queue.append(neighbor)
        shelter_distances.append(distances)

    robot_count = len(start)

    @lru_cache(maxsize=None)
    def heuristic(state: tuple[tuple[int, int], ...]) -> int:
        @lru_cache(maxsize=None)
        def assign(robot_index: int, shelter_mask: int) -> int:
            if robot_index == robot_count:
                return 0

            result = inf
            position = state[robot_index]
            for shelter_index, shelter in enumerate(shelters):
                if shelter_mask & (1 << shelter_index):
                    continue
                distance = shelter_distances[shelter_index].get(position, inf)
                if distance == inf:
                    continue
                candidate = max(
                    distance,
                    assign(robot_index + 1, shelter_mask | (1 << shelter_index)),
                )
                result = min(result, candidate)
            return result

        return int(assign(0, 0))

    shelter_set = set(shelters)

    def is_goal(state: tuple[tuple[int, int], ...]) -> bool:
        return all(position in shelter_set for position in state)

    if is_goal(start):
        return 0

    frontier = [(heuristic(start), 0, start)]
    best_distance = {start: 0}

    while frontier:
        _, distance, state = heappop(frontier)
        if best_distance.get(state) != distance:
            continue
        if is_goal(state):
            return distance

        for dr, dc in DIRECTIONS:
            targets = []
            for row, col in state:
                neighbor = (row + dr, col + dc)
                if neighbor in open_cells:
                    targets.append(neighbor)
                else:
                    targets.append((row, col))

            if len(set(targets)) != len(targets):
                continue

            next_state = tuple(sorted(targets))
            if next_state == state:
                continue

            next_distance = distance + 1
            if next_distance >= best_distance.get(next_state, inf):
                continue

            best_distance[next_state] = next_distance
            estimate = next_distance + heuristic(next_state)
            heappush(frontier, (estimate, next_distance, next_state))

    raise ValueError("Region has no broadcast-mode solution")


EXAMPLE_REGIONS = [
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


if __name__ == "__main__":
    puzzle_input = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"

    if puzzle_input.exists():
        regions = parse_regions(puzzle_input.read_text())
        values = [minimum_broadcast_instructions(region) for region in regions]
        answer = 1
        for value in values:
            answer *= value
        print(answer)
    else:
        raise SystemExit("Missing puzzle input: inputs/day10/puzzle_input.txt")
