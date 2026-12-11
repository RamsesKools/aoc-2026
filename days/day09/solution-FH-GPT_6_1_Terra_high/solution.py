"""Repair the determinable traces on the Day 9 mainboard."""

from collections import deque
from pathlib import Path
import sys

# Directions are encoded clockwise, so opposite directions differ by 2.
DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))
SHAPES = {
    "|": frozenset((0, 2)),
    "-": frozenset((1, 3)),
    "F": frozenset((1, 2)),
    "7": frozenset((2, 3)),
    "L": frozenset((0, 1)),
    "J": frozenset((0, 3)),
    "#": frozenset(),
}
TIMES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}


def repair(text: str) -> list[str]:
    grid = text.strip().splitlines()
    if not grid or any(len(row) != len(grid[0]) for row in grid):
        raise ValueError("expected a nonempty rectangular grid")
    height, width = len(grid), len(grid[0])
    possible = [
        [set(TIMES) if tile == "." else {tile} for tile in row]
        for row in grid
    ]
    # The board's exterior cannot connect to any trace.
    for r in range(height):
        for c in range(width):
            for d, (dr, dc) in enumerate(DIRECTIONS):
                if not (0 <= r + dr < height and 0 <= c + dc < width):
                    possible[r][c] = {s for s in possible[r][c] if d not in SHAPES[s]}
            if not possible[r][c]:
                raise ValueError(f"no valid shape at {(r, c)}")

    queue = deque((r, c) for r in range(height) for c in range(width))
    while queue:
        r, c = queue.popleft()
        for d, (dr, dc) in enumerate(DIRECTIONS):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < height and 0 <= nc < width):
                continue
            # A connection must be present on both sides, or on neither side.
            allowed = {d in SHAPES[s] for s in possible[r][c]}
            opposite = (d + 2) % 4
            old = possible[nr][nc]
            new = {s for s in old if (opposite in SHAPES[s]) in allowed}
            if not new:
                raise ValueError(f"no valid shape at {(nr, nc)}")
            if new != old:
                possible[nr][nc] = new
                queue.append((nr, nc))

    return ["".join(next(iter(cell)) if len(cell) == 1 else "." for cell in row)
            for row in possible]


def print_time(grid: list[str]) -> int:
    return sum(TIMES.get(tile, 0) * (1 + r + 1000 * c)
               for r, row in enumerate(grid) for c, tile in enumerate(row))


def solve(text: str) -> int:
    return print_time(repair(text))


def repair_loop(text: str) -> list[str]:
    """Complete a single circuit using degree and premature-loop constraints."""
    grid = text.strip().splitlines()
    if not grid or not grid[0] or any(len(row) != len(grid[0]) for row in grid):
        raise ValueError("expected a nonempty rectangular grid")
    if any(tile not in SHAPES and tile != '.' for row in grid for tile in row):
        raise ValueError("unknown tile")
    height, width = len(grid), len(grid[0])
    for r, row in enumerate(grid):
        for c, tile in enumerate(row):
            if tile not in ('.', '#'):
                for d in SHAPES[tile]:
                    dr, dc = DIRECTIONS[d]
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < height and 0 <= nc < width) or grid[nr][nc] == '#':
                        raise ValueError(f"trace points outside board at {(r, c)}")
    positions = [(r, c) for r in range(height) for c in range(width)
                 if grid[r][c] != '#']
    indices = {pos: i for i, pos in enumerate(positions)}
    n = len(positions)
    edges = []
    adjacent = [[] for _ in positions]
    for i, (r, c) in enumerate(positions):
        for d in (1, 2):
            dr, dc = DIRECTIONS[d]
            j = indices.get((r + dr, c + dc))
            if j is not None:
                e = len(edges)
                edges.append((i, j, d))
                adjacent[i].append(e)
                adjacent[j].append(e)
    states = [-1] * len(edges)  # unknown, absent, present
    degree = [0] * n
    unknown = [len(es) for es in adjacent]
    parent = list(range(n))
    size = [1] * n
    endpoints = [{i} for i in range(n)]
    pending = deque()

    def root(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def assign(e, value):
        if states[e] != -1:
            if states[e] != value:
                raise ValueError('inconsistent edge constraints')
            return
        a, b, _ = edges[e]
        states[e] = value
        unknown[a] -= 1
        unknown[b] -= 1
        if value:
            degree[a] += 1
            degree[b] += 1
            ra, rb = root(a), root(b)
            if ra == rb:
                if size[ra] != n:
                    raise ValueError('premature loop')
            else:
                if size[ra] < size[rb]:
                    ra, rb = rb, ra
                parent[rb] = ra
                size[ra] += size[rb]
                endpoints[ra] = {v for v in endpoints[ra] | endpoints[rb] if degree[v] < 2}
                if size[ra] < n and len(endpoints[ra]) == 2:
                    x, y = endpoints[ra]
                    for edge in adjacent[x]:
                        u, v, _ = edges[edge]
                        if (u == y or v == y) and states[edge] == -1:
                            pending.append((edge, 0))
        for v in (a, b):
            if degree[v] > 2 or degree[v] + unknown[v] < 2:
                raise ValueError('invalid trace degree')
            if degree[v] == 2:
                pending.extend((edge, 0) for edge in adjacent[v] if states[edge] == -1)
            elif degree[v] + unknown[v] == 2:
                pending.extend((edge, 1) for edge in adjacent[v] if states[edge] == -1)

    for e, (a, b, d) in enumerate(edges):
        for v, direction in ((a, d), (b, (d + 2) % 4)):
            r, c = positions[v]
            tile = grid[r][c]
            if tile != '.':
                pending.append((e, int(direction in SHAPES[tile])))
    for v in range(n):
        if unknown[v] < 2:
            raise ValueError('invalid trace degree')
        if unknown[v] == 2:
            pending.extend((e, 1) for e in adjacent[v])
    while pending:
        assign(*pending.popleft())
    remaining = states.count(-1)
    if remaining:
        raise ValueError(f'{remaining} edges remain undecided')
    shape_from_directions = {directions: s for s, directions in SHAPES.items()}
    result = [list(row) for row in grid]
    for v, (r, c) in enumerate(positions):
        directions = set()
        for e in adjacent[v]:
            if states[e] == 1:
                a, b, d = edges[e]
                directions.add(d if a == v else (d + 2) % 4)
        result[r][c] = shape_from_directions[frozenset(directions)]
    return [''.join(row) for row in result]


if __name__ == "__main__":
    input_path = (Path(sys.argv[1]) if len(sys.argv) > 1 else
                  Path(__file__).resolve().parents[3] / "inputs/day09/puzzle_input.txt")
    text = input_path.read_text()
    print(f"Part 1: {solve(text)}")
    print(f"Part 2: {print_time(repair_loop(text))}")
