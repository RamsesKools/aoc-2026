from pathlib import Path


DIRECTIONS = {
    "|": {(-1, 0), (1, 0)},
    "-": {(0, -1), (0, 1)},
    "F": {(1, 0), (0, 1)},
    "7": {(1, 0), (0, -1)},
    "L": {(-1, 0), (0, 1)},
    "J": {(-1, 0), (0, -1)},
}

BASE_PRINT_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
NEIGHBORS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def deduce(board):
    height = len(board)
    width = len(board[0])
    domains = {}

    for row in range(height):
        for col in range(width):
            tile = board[row][col]
            if tile in DIRECTIONS:
                domains[row, col] = {tile}
            elif tile == ".":
                domains[row, col] = set(DIRECTIONS)

    changed = True
    while changed:
        changed = False
        for (row, col), candidates in list(domains.items()):
            tile = board[row][col]
            if tile != "." or len(candidates) <= 1:
                continue

            remaining = set(candidates)
            for candidate in candidates:
                for dr, dc in NEIGHBORS:
                    neighbor_row = row + dr
                    neighbor_col = col + dc
                    candidate_connects = (dr, dc) in DIRECTIONS[candidate]

                    if not (0 <= neighbor_row < height and 0 <= neighbor_col < width):
                        supported = not candidate_connects
                    else:
                        neighbor_tile = board[neighbor_row][neighbor_col]
                        if neighbor_tile == "#":
                            supported = not candidate_connects
                        elif neighbor_tile == ".":
                            supported = any(
                                ((-dr, -dc) in DIRECTIONS[neighbor_candidate]) == candidate_connects
                                for neighbor_candidate in domains[neighbor_row, neighbor_col]
                            )
                        else:
                            neighbor_connects = (-dr, -dc) in DIRECTIONS[neighbor_tile]
                            supported = candidate_connects == neighbor_connects

                    if not supported:
                        remaining.remove(candidate)
                        break

            if remaining != candidates:
                domains[row, col] = remaining
                changed = True

    return domains


def print_time(board, domains):
    height = len(board)
    width = len(board[0])
    total = 0

    for row in range(height):
        for col in range(width):
            tile = board[row][col]
            candidates = domains[row, col] if (row, col) in domains else set()
            if tile in DIRECTIONS:
                deduced = tile
            elif tile == "." and len(candidates) == 1:
                deduced = next(iter(candidates))
            else:
                continue

            position_factor = 1 + row + 1000 * col
            total += BASE_PRINT_TIME[deduced] * position_factor

    return total


def solve(board):
    domains = deduce(board)
    return print_time(board, domains)


def propagate(board, initial_domains):
    height = len(board)
    width = len(board[0])
    domains = {position: set(candidates) for position, candidates in initial_domains.items()}

    changed = True
    while changed:
        changed = False
        for (row, col), candidates in list(domains.items()):
            if not candidates:
                return None

            remaining = set(candidates)
            for candidate in candidates:
                for dr, dc in NEIGHBORS:
                    neighbor_row = row + dr
                    neighbor_col = col + dc
                    candidate_connects = (dr, dc) in DIRECTIONS[candidate]

                    if not (0 <= neighbor_row < height and 0 <= neighbor_col < width):
                        supported = not candidate_connects
                    else:
                        neighbor_position = (neighbor_row, neighbor_col)
                        neighbor_tile = board[neighbor_row][neighbor_col]
                        if neighbor_tile == "#":
                            supported = not candidate_connects
                        elif neighbor_position in domains:
                            supported = any(
                                ((-dr, -dc) in DIRECTIONS[neighbor_candidate]) == candidate_connects
                                for neighbor_candidate in domains[neighbor_position]
                            )
                        else:
                            supported = not candidate_connects

                    if not supported:
                        remaining.remove(candidate)
                        break

            if remaining != candidates:
                if not remaining:
                    return None
                domains[row, col] = remaining
                changed = True


    # Every remaining repair must belong to one possible-edge component.
    trace_positions = set(domains)
    if trace_positions:
        seen = {next(iter(trace_positions))}
        stack = [next(iter(seen))]
        while stack:
            row, col = stack.pop()
            for dr, dc in NEIGHBORS:
                neighbor = (row + dr, col + dc)
                if neighbor not in trace_positions or neighbor in seen:
                    continue
                possible = any(
                    (dr, dc) in DIRECTIONS[tile]
                    and (-dr, -dc) in DIRECTIONS[neighbor_tile]
                    for tile in domains[row, col]
                    for neighbor_tile in domains[neighbor]
                )
                if possible:
                    seen.add(neighbor)
                    stack.append(neighbor)
        if seen != trace_positions:
            return None

    return domains


def valid_complete_circuit(board, domains):
    height = len(board)
    width = len(board[0])
    trace_positions = set()

    for (row, col), candidates in domains.items():
        if len(candidates) != 1:
            return False
        tile = next(iter(candidates))
        trace_positions.add((row, col))

        for dr, dc in NEIGHBORS:
            neighbor_row = row + dr
            neighbor_col = col + dc
            neighbor_position = (neighbor_row, neighbor_col)
            neighbor_connects = (
                0 <= neighbor_row < height
                and 0 <= neighbor_col < width
                and neighbor_position in domains
                and (-dr, -dc) in DIRECTIONS[next(iter(domains[neighbor_position]))]
            )
            if ((dr, dc) in DIRECTIONS[tile]) != neighbor_connects:
                return False

    if not trace_positions:
        return False

    start = next(iter(trace_positions))
    seen = {start}
    stack = [start]
    while stack:
        row, col = stack.pop()
        tile = next(iter(domains[row, col]))
        for dr, dc in DIRECTIONS[tile]:
            neighbor = (row + dr, col + dc)
            if neighbor in trace_positions and neighbor not in seen:
                seen.add(neighbor)
                stack.append(neighbor)

    return seen == trace_positions


def solve_part_two(board, limit=2):
    height = len(board)
    width = len(board[0])
    initial_domains = {}

    for row in range(height):
        for col in range(width):
            tile = board[row][col]
            if tile in DIRECTIONS:
                initial_domains[row, col] = {tile}
            elif tile == ".":
                initial_domains[row, col] = set(DIRECTIONS)

    solutions = []

    def search(domains):
        domains = propagate(board, domains)
        if domains is None:
            return

        unknown = [
            position for position, candidates in domains.items()
            if board[position[0]][position[1]] == "." and len(candidates) > 1
        ]
        if not unknown:
            if valid_complete_circuit(board, domains):
                solutions.append(domains)
            return

        position = min(unknown, key=lambda p: len(domains[p]))
        for candidate in sorted(domains[position]):
            branch = {key: set(value) for key, value in domains.items()}
            branch[position] = {candidate}
            search(branch)
            if len(solutions) >= limit:
                return

    search(initial_domains)
    if not solutions:
        raise RuntimeError("No fully repaired circuit found")

    repairs = []
    for domains in solutions:
        total = 0
        for (row, col), candidates in domains.items():
            tile = next(iter(candidates))
            total += BASE_PRINT_TIME[tile] * (1 + row + 1000 * col)
        repairs.append(total)

    return solutions, repairs


def main():
    puzzle_input = Path(__file__).resolve().parents[3] / "inputs" / "day09" / "puzzle_input.txt"
    board = puzzle_input.read_text().strip().splitlines()
    part_two, costs = solve_part_two(board)
    print(costs[0])


if __name__ == "__main__":
    main()
