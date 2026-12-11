from pathlib import Path

UP, RIGHT, DOWN, LEFT = 1, 2, 4, 8
ALL_SIDES = UP | RIGHT | DOWN | LEFT
FORWARD = ((0, 1, RIGHT, LEFT), (1, 0, DOWN, UP))
CONNECTIONS = {
    "|": UP | DOWN,
    "-": LEFT | RIGHT,
    "F": DOWN | RIGHT,
    "7": DOWN | LEFT,
    "L": UP | RIGHT,
    "J": UP | LEFT,
}
SHAPES = {mask: tile for tile, mask in CONNECTIONS.items()}
PRINT_TIMES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
UNKNOWN, REQUIRED, FORBIDDEN = 0, 1, -1


def deduce(board: list[str], *, single_loop: bool = False) -> list[str]:
    """Propagate forced connections, ignoring or enforcing the no-subloops rule."""
    tiles = [(r, c) for r, line in enumerate(board) for c, tile in enumerate(line) if tile != "#"]
    n = len(tiles)
    indices = {pos: i for i, pos in enumerate(tiles)}
    incident: list[list[int]] = [[] for _ in tiles]
    edges: list[tuple[int, int, int, int]] = []
    edge_between: dict[tuple[int, int], int] = {}
    for i, (row, col) in enumerate(tiles):
        sides = CONNECTIONS.get(board[row][col], ALL_SIDES)
        for dr, dc, side, opposite in FORWARD:
            nr, nc = row + dr, col + dc
            j = indices.get((nr, nc))
            if j is None or not sides & side:
                continue
            if not CONNECTIONS.get(board[nr][nc], ALL_SIDES) & opposite:
                continue
            # A known trace allows just two sides, so degree propagation
            # will require both of those edges as soon as it visits that tile.
            e = len(edges)
            edges.append((i, j, side, opposite))
            edge_between[i, j] = edge_between[j, i] = e
            incident[i].append(e)
            incident[j].append(e)

    states = [UNKNOWN] * len(edges)
    masks = [0] * n
    degree = [0] * n
    available = [len(adjacent) for adjacent in incident]  # Required or still unknown
    pending: list[tuple[int, int]] = []

    def enforce_degree(v: int) -> None:
        if degree[v] > 2 or available[v] < 2:
            raise ValueError(f"Cannot fit a trace at {tiles[v]}")
        if degree[v] == 2:
            state = FORBIDDEN
        elif available[v] == 2:
            state = REQUIRED
        else:
            return
        pending.extend((e, state) for e in incident[v] if states[e] == UNKNOWN)

    for v in range(n):
        enforce_degree(v)

    # Until the final edge, the required edges form paths. Track only the
    # opposite endpoint of each path, treating a lone tile as a length-zero path.
    partner = list(range(n))
    required_count = 0
    while pending:
        e, state = pending.pop()
        if states[e] != UNKNOWN:
            if states[e] != state:
                raise ValueError("An edge is both required and forbidden")
            continue
        states[e] = state
        i, j, side, opposite = edges[e]
        if state == FORBIDDEN:
            available[i] -= 1
            available[j] -= 1
        else:
            if degree[i] == 2 or degree[j] == 2:
                raise ValueError("Cannot add an edge to a completed trace")
            degree[i] += 1
            degree[j] += 1
            masks[i] |= side
            masks[j] |= opposite
            required_count += 1
            if single_loop:
                a, b = partner[i], partner[j]
                if a == j:
                    if required_count != n:
                        raise ValueError("A circuit closed before visiting every trace")
                else:
                    partner[a], partner[b] = b, a
                    if required_count < n - 1:
                        # Joining i and j splices two paths, with a and b now
                        # at the ends. Connecting a to b would close a subloop.
                        closing = edge_between.get((a, b))
                        if closing is not None and states[closing] == UNKNOWN:
                            pending.append((closing, FORBIDDEN))
        enforce_degree(i)
        enforce_degree(j)

    if single_loop and required_count != n:
        raise ValueError("Loop and degree deductions did not finish the board")
    repaired = [list(line) for line in board]
    for (row, col), mask in zip(tiles, masks):
        repaired[row][col] = SHAPES.get(mask, ".")
    return ["".join(line) for line in repaired]


def print_time(board: list[str]) -> int:
    return sum(
        PRINT_TIMES.get(tile, 0) * (1 + row + 1000 * col)
        for row, line in enumerate(board)
        for col, tile in enumerate(line)
    )


def part1(board: list[str]) -> int:
    return print_time(deduce(board))


def part2(board: list[str]) -> int:
    return print_time(deduce(board, single_loop=True))


if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[3] / "inputs/day09/puzzle_input.txt"
    board = input_path.read_text().splitlines()
    print(part1(board))
    print(part2(board))
