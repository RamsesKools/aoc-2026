from collections import deque
from pathlib import Path
import sys


# Directions are north, east, south, west; each shape mask uses those same bits.
DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))
OPPOSITE = (2, 3, 0, 1)
PORT_BITS = (1, 2, 4, 8)
SHAPES = {
    "|": (1 | 4, 2),
    "-": (2 | 8, 3),
    "F": (2 | 4, 5),
    "7": (4 | 8, 7),
    "L": (1 | 2, 11),
    "J": (1 | 8, 13),
}
SHAPE_FOR_MASK = {mask: char for char, (mask, _) in SHAPES.items()}
ALL_TRACE_MASKS = tuple(mask for mask, _ in SHAPES.values())


def make_problem(lines):
    rows = len(lines)
    cols = len(lines[0])
    if any(len(line) != cols for line in lines):
        raise ValueError("The board must be rectangular")

    tiles = []
    domains = []
    for r, line in enumerate(lines):
        for c, tile in enumerate(line):
            tiles.append(tile)
            if tile == "#":
                candidates = (0,)
            elif tile == ".":
                candidates = ALL_TRACE_MASKS
            elif tile in SHAPES:
                candidates = (SHAPES[tile][0],)
            else:
                raise ValueError(f"Unknown tile: {tile!r}")

            candidates = tuple(
                mask for mask in candidates
                if not (
                    (r == 0 and mask & 1)
                    or (c == cols - 1 and mask & 2)
                    or (r == rows - 1 and mask & 4)
                    or (c == 0 and mask & 8)
                )
            )
            if not candidates:
                raise ValueError(f"Tile at ({r}, {c}) cannot fit the board")
            domains.append(set(candidates))

    neighbors = [[] for _ in tiles]
    for r in range(rows):
        for c in range(cols):
            cell = r * cols + c
            for direction, (dr, dc) in enumerate(DIRECTIONS):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols:
                    neighbors[cell].append((nr * cols + nc, direction))

    return rows, cols, tiles, domains, neighbors


def propagate(domains, neighbors, queue=None):
    if queue is None:
        queue = deque(
            (cell, neighbor, direction)
            for cell, adjacent in enumerate(neighbors)
            for neighbor, direction in adjacent
        )
    else:
        queue = deque(queue)

    while queue:
        cell, neighbor, direction = queue.popleft()
        source = domains[cell]
        other = domains[neighbor]
        bit = PORT_BITS[direction]
        opposite_bit = PORT_BITS[OPPOSITE[direction]]
        reduced = {
            mask for mask in source
            if any(bool(mask & bit) == bool(candidate & opposite_bit)
                   for candidate in other)
        }
        if reduced == source:
            continue
        if not reduced:
            return False
        domains[cell] = reduced
        for adjacent, outgoing_direction in neighbors[cell]:
            if adjacent != neighbor:
                queue.append(
                    (adjacent, cell, OPPOSITE[outgoing_direction])
                )
    return True


def part1(lines):
    rows, cols, tiles, domains, neighbors = make_problem(lines)
    if not propagate(domains, neighbors):
        raise ValueError("Inconsistent board")

    total = 0
    repaired = []
    for r in range(rows):
        row = []
        for c in range(cols):
            cell = r * cols + c
            tile = tiles[cell]
            if tile == "#":
                row.append("#")
            elif len(domains[cell]) == 1:
                mask = next(iter(domains[cell]))
                shape = SHAPE_FOR_MASK[mask]
                row.append(shape)
                total += SHAPES[shape][1] * (1 + r + 1000 * c)
            else:
                row.append(".")
        repaired.append("".join(row))
    return total, repaired


def connectivity_is_possible(domains, neighbors, trace_cells):
    """Check forced short circuits and connectivity of all still-possible edges."""
    forced_graph = {cell: [] for cell in trace_cells}
    possible_graph = {cell: [] for cell in trace_cells}

    for cell in trace_cells:
        for neighbor, direction in neighbors[cell]:
            if neighbor not in forced_graph or neighbor < cell:
                continue
            bit = PORT_BITS[direction]
            other_bit = PORT_BITS[OPPOSITE[direction]]
            cell_values = [bool(mask & bit) for mask in domains[cell]]
            other_values = [bool(mask & other_bit) for mask in domains[neighbor]]
            if True in cell_values and True in other_values:
                possible_graph[cell].append(neighbor)
                possible_graph[neighbor].append(cell)
            if all(cell_values) and all(other_values):
                forced_graph[cell].append(neighbor)
                forced_graph[neighbor].append(cell)

    # A proper cycle can never be joined to the rest of a degree-two circuit.
    seen = set()
    for start in trace_cells:
        if start in seen:
            continue
        component = []
        stack = [start]
        seen.add(start)
        while stack:
            cell = stack.pop()
            component.append(cell)
            for neighbor in forced_graph[cell]:
                if neighbor not in seen:
                    seen.add(neighbor)
                    stack.append(neighbor)
        if len(component) < len(trace_cells) and all(
            len(forced_graph[cell]) == 2 for cell in component
        ):
            return False

    # Any final single loop must be connected even using all possible edges.
    start = trace_cells[0]
    reached = {start}
    stack = [start]
    while stack:
        cell = stack.pop()
        for neighbor in possible_graph[cell]:
            if neighbor not in reached:
                reached.add(neighbor)
                stack.append(neighbor)
    return len(reached) == len(trace_cells)


def branching_queue(cell, neighbors):
    queue = []
    for neighbor, direction in neighbors[cell]:
        queue.append((neighbor, cell, OPPOSITE[direction]))
        queue.append((cell, neighbor, direction))
    return queue


def solve_single_circuit(lines):
    rows, cols, tiles, initial_domains, neighbors = make_problem(lines)
    if not propagate(initial_domains, neighbors):
        raise ValueError("Inconsistent board")
    trace_cells = [cell for cell, tile in enumerate(tiles) if tile != "#"]
    if not connectivity_is_possible(initial_domains, neighbors, trace_cells):
        raise ValueError("No single-circuit solution is possible")

    sys.setrecursionlimit(max(sys.getrecursionlimit(), len(trace_cells) + 1000))

    def search(domains):
        branch = None
        branch_rank = None
        for cell in trace_cells:
            size = len(domains[cell])
            if size <= 1:
                continue
            # Prefer the smallest domain, breaking ties toward constrained cells.
            rank = (
                size,
                -sum(len(domains[n]) == 1 for n, _ in neighbors[cell]),
            )
            if branch_rank is None or rank < branch_rank:
                branch = cell
                branch_rank = rank

        if branch is None:
            return domains

        for candidate in sorted(domains[branch]):
            next_domains = [set(domain) for domain in domains]
            next_domains[branch] = {candidate}
            if not propagate(
                next_domains, neighbors, branching_queue(branch, neighbors)
            ):
                continue
            if not connectivity_is_possible(next_domains, neighbors, trace_cells):
                continue
            result = search(next_domains)
            if result is not None:
                return result
        return None

    solution = search(initial_domains)
    if solution is None:
        raise ValueError("No single-circuit solution found")

    total = 0
    repaired = []
    for r in range(rows):
        row = []
        for c in range(cols):
            cell = r * cols + c
            if tiles[cell] == "#":
                row.append("#")
                continue
            if len(solution[cell]) != 1:
                raise ValueError("Search returned an incomplete solution")
            shape = SHAPE_FOR_MASK[next(iter(solution[cell]))]
            row.append(shape)
            total += SHAPES[shape][1] * (1 + r + 1000 * c)
        repaired.append("".join(row))

    return total, repaired


def main():
    input_path = Path(__file__).resolve().parents[3] / "inputs/day09/puzzle_input.txt"
    lines = input_path.read_text().splitlines()
    answer, _ = solve_single_circuit(lines)
    print(answer)


if __name__ == "__main__":
    main()
