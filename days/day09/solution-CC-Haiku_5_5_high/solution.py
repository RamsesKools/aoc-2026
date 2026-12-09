"""Advent of Code 2026, day 9: Peaceful Parlor.

Part one: every tile keeps the set of directions it could still connect to.
Obstructions have none, traces have their two fixed directions, and damaged
tiles start with all four. A direction is dropped when the neighbour in that
direction cannot connect back. A direction is also forced when a neighbour that
is already fully determined points at the tile. This is repeated until nothing
changes. A damaged tile with exactly two directions left is deduced.

Part two: all non-obstruction tiles must form one closed loop. The same
propagation runs first. Then a search branches on the most constrained tile,
rejects loops that close early (checked with union-find), and stops when the
board is fully determined.
"""

from __future__ import annotations

import sys
from collections import deque
from itertools import combinations
from pathlib import Path

DIRECTIONS = {"N": (-1, 0), "S": (1, 0), "E": (0, 1), "W": (0, -1)}
OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}

TRACE_CONNECTIONS = {
    "|": frozenset("NS"),
    "-": frozenset("EW"),
    "F": frozenset("SE"),
    "7": frozenset("SW"),
    "L": frozenset("NE"),
    "J": frozenset("NW"),
}
CONNECTIONS_TRACE = {connections: trace for trace, connections in TRACE_CONNECTIONS.items()}
PRINT_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

DEFAULT_INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day09" / "puzzle_input.txt"

Pos = tuple[int, int]


def possible_connections(grid: list[str]) -> dict[Pos, set[str]]:
    """Map every tile to the directions it could still connect to."""
    possible: dict[Pos, set[str]] = {}
    for row, line in enumerate(grid):
        for col, char in enumerate(line):
            if char == "#":
                possible[(row, col)] = set()
            elif char == ".":
                possible[(row, col)] = set(DIRECTIONS)
            elif char in TRACE_CONNECTIONS:
                possible[(row, col)] = set(TRACE_CONNECTIONS[char])
            else:
                raise ValueError(f"unknown tile {char!r} at {(row, col)}")
    return possible


def propagate(possible: dict[Pos, set[str]], changed: list[Pos] | None = None) -> bool:
    """Narrow the options until nothing changes. Returns False on a contradiction.

    `changed` lists the tiles to check first; by default every tile is checked.
    """
    start = list(possible) if changed is None else changed
    queue: deque[Pos] = deque(start)
    queued = set(start)
    while queue:
        pos = queue.popleft()
        queued.discard(pos)
        row, col = pos
        directions = possible[pos]
        removed = False
        for direction in list(directions):
            dr, dc = DIRECTIONS[direction]
            # Outside the board counts as an empty tile, so nothing connects there.
            neighbour = possible.get((row + dr, col + dc), set())
            if OPPOSITE[direction] not in neighbour:
                directions.discard(direction)
                removed = True
        if len(directions) > 2:
            # A neighbour with exactly two connections that points at this tile forces that direction.
            forced = set()
            for direction in directions:
                dr, dc = DIRECTIONS[direction]
                neighbour = possible.get((row + dr, col + dc), set())
                if len(neighbour) == 2 and OPPOSITE[direction] in neighbour:
                    forced.add(direction)
            if len(forced) > 2:
                return False
            if len(forced) == 2:
                # A tile has exactly two connections, so these two are the only ones.
                directions.intersection_update(forced)
                removed = True
        if removed:
            if len(directions) < 2:
                # Obstructions never lose directions (they start empty), so this is a trace or damaged tile.
                return False
            # The neighbours' options may depend on this tile, so check them again.
            for dr, dc in [(0, 0), *DIRECTIONS.values()]:
                nxt = (row + dr, col + dc)
                if nxt in possible and nxt not in queued:
                    queue.append(nxt)
                    queued.add(nxt)
    return True


def deduce_traces(grid: list[str]) -> dict[Pos, str]:
    """Return the trace tile at every position that is known, both given and deduced (part one)."""
    possible = possible_connections(grid)
    if not propagate(possible):
        raise ValueError("contradiction while deducing traces")
    traces: dict[Pos, str] = {}
    for pos, directions in possible.items():
        row, col = pos
        char = grid[row][col]
        if char == "#":
            continue
        if len(directions) > 2:
            # Not deducible yet.
            continue
        if len(directions) != 2:
            raise ValueError(
                f"contradiction at {pos}: tile {char!r} can only connect to {sorted(directions)}"
            )
        traces[pos] = CONNECTIONS_TRACE[frozenset(directions)]
    return traces


def total_print_time(grid: list[str]) -> int:
    """Part one: sum of base print time times position factor (1 + row + 1000 * col) over known traces."""
    return sum(
        PRINT_TIME[trace] * (1 + row + 1000 * col)
        for (row, col), trace in deduce_traces(grid).items()
    )


def render_board(grid: list[str]) -> list[str]:
    """The board with every deduced trace filled in and undeduced damaged tiles left as '.'."""
    traces = deduce_traces(grid)
    return ["".join(traces.get((row, col), char) for col, char in enumerate(line))
            for row, line in enumerate(grid)]


def _loop_is_valid(possible: dict[Pos, set[str]], total: int) -> bool:
    """Reject a state when the definite connections already close a loop that misses some traces."""
    parent: dict[Pos, Pos] = {}

    def find(pos: Pos) -> Pos:
        parent.setdefault(pos, pos)
        while parent[pos] != pos:
            parent[pos] = parent[parent[pos]]
            pos = parent[pos]
        return pos

    definite = [pos for pos, directions in possible.items() if len(directions) == 2]
    edges: set[frozenset[Pos]] = set()
    for pos in definite:
        row, col = pos
        for direction in possible[pos]:
            dr, dc = DIRECTIONS[direction]
            edges.add(frozenset((pos, (row + dr, col + dc))))

    has_cycle = False
    for edge in edges:
        a, b = tuple(edge)
        root_a, root_b = find(a), find(b)
        if root_a == root_b:
            has_cycle = True
        else:
            parent[root_a] = root_b

    if len(definite) == total:
        # Every trace has two definite connections, so the graph is a set of cycles. Only one is allowed.
        return len({find(pos) for pos in definite}) == 1
    # A closed loop before every trace is placed can never include the rest.
    return not has_cycle


def _search(possible: dict[Pos, set[str]], total: int) -> dict[Pos, set[str]] | None:
    if not _loop_is_valid(possible, total):
        return None
    undecided = [pos for pos, directions in possible.items() if len(directions) > 2]
    if not undecided:
        return possible
    pos = min(undecided, key=lambda p: len(possible[p]))
    row, col = pos
    neighbours = [(row, col)] + [(row + dr, col + dc) for dr, dc in DIRECTIONS.values()]
    for pair in combinations(sorted(possible[pos]), 2):
        trial = {key: set(value) for key, value in possible.items()}
        trial[pos] = set(pair)
        if not propagate(trial, [p for p in neighbours if p in trial]):
            continue
        result = _search(trial, total)
        if result is not None:
            return result
    return None


def solve_loop(grid: list[str]) -> dict[Pos, set[str]]:
    """Part two: the connections of every trace on the single loop."""
    possible = possible_connections(grid)
    if not propagate(possible):
        raise ValueError("contradiction before searching")
    total = sum(1 for line in grid for char in line if char != "#")
    solved = _search(possible, total)
    if solved is None:
        raise ValueError("no single loop found")
    # Obstructions have no connections, so they are not part of the loop.
    return {pos: directions for pos, directions in solved.items() if directions}


def loop_print_time(grid: list[str]) -> int:
    """Part two: print time of the single loop, with position factor (1 + row + 1000 * col)."""
    total = 0
    for (row, col), directions in solve_loop(grid).items():
        if len(directions) != 2:
            raise ValueError(f"tile {(row, col)} is not fully determined")
        trace = CONNECTIONS_TRACE[frozenset(directions)]
        total += PRINT_TIME[trace] * (1 + row + 1000 * col)
    return total


def read_grid(path: Path) -> list[str]:
    return [line.strip() for line in path.read_text().splitlines() if line.strip()]


def main(argv: list[str]) -> None:
    path = Path(argv[1]) if len(argv) > 1 else DEFAULT_INPUT
    grid = read_grid(path)
    print(f"part one: {total_print_time(grid)}")
    print(f"part two: {loop_print_time(grid)}")


if __name__ == "__main__":
    main(sys.argv)
