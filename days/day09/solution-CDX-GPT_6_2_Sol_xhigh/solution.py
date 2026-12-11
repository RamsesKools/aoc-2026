from collections import deque
from pathlib import Path


INPUT = Path(__file__).resolve().parents[3] / "inputs/day09/puzzle_input.txt"
N, E, S, W = 1, 2, 4, 8
DIRECTIONS = ((-1, 0, N, S), (0, 1, E, W), (1, 0, S, N), (0, -1, W, E))
MASK = {"|": N | S, "-": E | W, "F": S | E, "7": S | W, "L": N | E, "J": N | W}
SHAPE = {mask: shape for shape, mask in MASK.items()}
BASE_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
Point = tuple[int, int]
Domains = dict[Point, tuple[int, ...]]


def initial_domains(board: list[str]) -> Domains:
    all_shapes = tuple(SHAPE)
    return {
        (row, col): all_shapes if tile == "." else (MASK[tile],)
        for row, line in enumerate(board)
        for col, tile in enumerate(line)
        if tile != "#"
    }


def narrow(
    domains: Domains, queue: deque[Point], point: Point, choices: tuple[int, ...]
) -> None:
    if not choices:
        raise ValueError(f"No possible trace at {point}")
    if choices != domains[point]:
        domains[point] = choices
        row, col = point
        for dr, dc, _, _ in DIRECTIONS:
            neighbor = row + dr, col + dc
            if neighbor in domains:
                queue.append(neighbor)


def propagate(domains: Domains, queue: deque[Point]) -> None:
    while queue:
        row, col = point = queue.popleft()
        choices = domains[point]
        for dr, dc, side, opposite in DIRECTIONS:
            neighbor = domains.get((row + dr, col + dc), (0,))
            if not any(mask & opposite for mask in neighbor):
                choices = tuple(mask for mask in choices if not mask & side)
            elif all(mask & opposite for mask in neighbor):
                choices = tuple(mask for mask in choices if mask & side)
        narrow(domains, queue, point, choices)


def draw(board: list[str], domains: Domains) -> list[str]:
    result = [list(line) for line in board]
    for (row, col), choices in domains.items():
        if len(choices) == 1:
            result[row][col] = SHAPE[choices[0]]
    return ["".join(line) for line in result]


def deduce(board: list[str]) -> list[str]:
    domains = initial_domains(board)
    propagate(domains, deque(domains))
    return draw(board, domains)


def rule_out_short_loops(domains: Domains, queue: deque[Point]) -> None:
    parent = {point: point for point in domains}
    size = dict.fromkeys(domains, 1)

    def root(point: Point) -> Point:
        while parent[point] != point:
            parent[point] = parent[parent[point]]
            point = parent[point]
        return point

    undecided = []
    for point, choices in domains.items():
        row, col = point
        # East and south suffice to visit each undirected edge once.
        for dr, dc, side, _ in DIRECTIONS[1:3]:
            if not any(mask & side for mask in choices):
                continue
            neighbor = row + dr, col + dc
            if any(not (mask & side) for mask in choices):
                undecided.append((point, neighbor, side))
                continue

            a, b = root(point), root(neighbor)
            if a == b:
                if size[a] != len(domains):
                    raise ValueError("A forced loop leaves other traces disconnected")
                continue
            if size[a] < size[b]:
                a, b = b, a
            parent[b] = a
            size[a] += size[b]

    # Adding an edge inside a forced path closes it. That is only allowed
    # once the path already contains all traces.
    for point, neighbor, side in undecided:
        a = root(point)
        if a == root(neighbor) and size[a] < len(domains):
            choices = tuple(mask for mask in domains[point] if not mask & side)
            narrow(domains, queue, point, choices)


def repair(board: list[str]) -> list[str]:
    domains = initial_domains(board)
    if not domains:
        raise ValueError("A circuit must contain traces")
    queue = deque(domains)
    while queue:
        propagate(domains, queue)
        rule_out_short_loops(domains, queue)
    if any(len(choices) != 1 for choices in domains.values()):
        raise ValueError("Could not deduce every trace")
    return draw(board, domains)


def print_time(board: list[str]) -> int:
    return sum(
        BASE_TIME.get(tile, 0) * (1 + row + 1000 * col)
        for row, line in enumerate(board)
        for col, tile in enumerate(line)
    )


def part1(board: list[str]) -> int:
    return print_time(deduce(board))


def part2(board: list[str]) -> int:
    return print_time(repair(board))


if __name__ == "__main__":
    board = INPUT.read_text().splitlines()
    print(part1(board))
    print(part2(board))
