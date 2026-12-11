from collections import deque
from pathlib import Path

SHAPES = {
    "|": frozenset(("U", "D")),
    "-": frozenset(("L", "R")),
    "F": frozenset(("D", "R")),
    "7": frozenset(("D", "L")),
    "L": frozenset(("U", "R")),
    "J": frozenset(("U", "L")),
}
DIRS_TO_SHAPE = {v: k for k, v in SHAPES.items()}
ALL_DIRS = frozenset(("U", "D", "L", "R"))
COSTS = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
DELTAS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
OPPOSITE = {"U": "D", "D": "U", "L": "R", "R": "L"}


def deduce_board(grid_str: str, single_loop: bool = False) -> list[list[str]]:
    grid = [list(row) for row in grid_str.strip().splitlines()]
    h, w = len(grid), len(grid[0])
    total_traces = sum(ch != "#" for row in grid for ch in row)

    yes = [[set() for _ in range(w)] for _ in range(h)]
    no = [[set() for _ in range(w)] for _ in range(h)]
    queue: deque[tuple[int, int]] = deque()
    in_queue = [[False] * w for _ in range(h)]

    def enqueue(r: int, c: int) -> None:
        if 0 <= r < h and 0 <= c < w and grid[r][c] != "#" and not in_queue[r][c]:
            in_queue[r][c] = True
            queue.append((r, c))

    for r in range(h):
        for c in range(w):
            ch = grid[r][c]
            if ch == "#":
                no[r][c] = set(ALL_DIRS)
                continue
            if ch in SHAPES:
                yes[r][c] = set(SHAPES[ch])
                no[r][c] = set(ALL_DIRS - SHAPES[ch])
            for d, (dr, dc) in DELTAS.items():
                nr, nc = r + dr, c + dc
                if not (0 <= nr < h and 0 <= nc < w) or grid[nr][nc] == "#":
                    no[r][c].add(d)
                elif grid[nr][nc] in SHAPES:
                    od = OPPOSITE[d]
                    if od in SHAPES[grid[nr][nc]]:
                        yes[r][c].add(d)
                    else:
                        no[r][c].add(d)
            enqueue(r, c)

    while True:
        while queue:
            r, c = queue.popleft()
            in_queue[r][c] = False

            if len(yes[r][c]) == 2 and len(no[r][c]) < 2:
                no[r][c] = set(ALL_DIRS - yes[r][c])
            elif len(no[r][c]) == 2 and len(yes[r][c]) < 2:
                yes[r][c] = set(ALL_DIRS - no[r][c])

            if grid[r][c] == "." and len(yes[r][c]) == 2:
                grid[r][c] = DIRS_TO_SHAPE[frozenset(yes[r][c])]

            if len(yes[r][c]) == 2:
                for d, (dr, dc) in DELTAS.items():
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] != "#":
                        od = OPPOSITE[d]
                        if d in yes[r][c] and od not in yes[nr][nc]:
                            yes[nr][nc].add(od)
                            enqueue(nr, nc)
                        elif d in no[r][c] and od not in no[nr][nc]:
                            no[nr][nc].add(od)
                            enqueue(nr, nc)

        if not single_loop:
            break

        # Ensure every trace forms a single closed loop by forbidding premature sub-loops
        visited = [[False] * w for _ in range(h)]
        found_new_constraint = False
        for r in range(h):
            for c in range(w):
                if grid[r][c] == "#" or visited[r][c] or not yes[r][c]:
                    continue
                comp = []
                stack = [(r, c)]
                visited[r][c] = True
                while stack:
                    cr, cc = stack.pop()
                    comp.append((cr, cc))
                    for d in yes[cr][cc]:
                        dr, dc = DELTAS[d]
                        nr, nc = cr + dr, cc + dc
                        if not visited[nr][nc]:
                            visited[nr][nc] = True
                            stack.append((nr, nc))
                if len(comp) < total_traces:
                    endpoints = [p for p in comp if len(yes[p[0]][p[1]]) < 2]
                    if len(endpoints) == 2:
                        (r1, c1), (r2, c2) = endpoints
                        for d, (dr, dc) in DELTAS.items():
                            if (r1 + dr, c1 + dc) == (r2, c2) and d not in no[r1][c1]:
                                od = OPPOSITE[d]
                                no[r1][c1].add(d)
                                no[r2][c2].add(od)
                                enqueue(r1, c1)
                                enqueue(r2, c2)
                                found_new_constraint = True

        if not found_new_constraint:
            break

    return grid


def calculate_print_time(grid: list[list[str]]) -> int:
    total = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in COSTS:
                pos_factor = 1 + r + 1000 * c
                total += COSTS[ch] * pos_factor
    return total


def solve_part1(grid_str: str) -> int:
    grid = deduce_board(grid_str, single_loop=False)
    return calculate_print_time(grid)


def solve_part2(grid_str: str) -> int:
    grid = deduce_board(grid_str, single_loop=True)
    return calculate_print_time(grid)


if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day09" / "puzzle_input.txt"
    puzzle_input = input_path.read_text()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
