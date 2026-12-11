from pathlib import Path
from collections import deque

SHAPES = {
    "|": frozenset("UD"),
    "-": frozenset("LR"),
    "F": frozenset("DR"),
    "7": frozenset("DL"),
    "L": frozenset("UR"),
    "J": frozenset("UL"),
}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
NEIGHBORS = (
    (-1, 0, "U", "D"),
    (1, 0, "D", "U"),
    (0, -1, "L", "R"),
    (0, 1, "R", "L"),
)
ALL = frozenset(SHAPES)


def solve(text: str) -> int:
    board = [line.strip() for line in text.splitlines() if line.strip()]
    height, width = len(board), len(board[0])
    if any(len(row) != width for row in board):
        raise ValueError("Board rows have different widths")

    domains = [
        [
            ({ch} if ch in SHAPES else (set() if ch == "#" else set(ALL)))
            for ch in row
        ]
        for row in board
    ]

    changed = True
    while changed:
        changed = False
        for r in range(height):
            for c in range(width):
                if board[r][c] == "#":
                    continue
                domain = domains[r][c]
                for dr, dc, direction, opposite in NEIGHBORS:
                    nr, nc = r + dr, c + dc
                    if (
                        not (0 <= nr < height and 0 <= nc < width)
                        or board[nr][nc] == "#"
                    ):
                        neighbor_domain = None
                    else:
                        neighbor_domain = domains[nr][nc]
                    revised = {
                        shape
                        for shape in domain
                        if (
                            direction not in SHAPES[shape]
                            if neighbor_domain is None
                            else any(
                                (direction in SHAPES[shape])
                                == (opposite in SHAPES[other])
                                for other in neighbor_domain
                            )
                        )
                    }
                    if revised != domain:
                        domains[r][c] = revised
                        changed = True
                        domain = revised

    total = 0
    for r in range(height):
        for c in range(width):
            domain = domains[r][c]
            if len(domain) == 1:
                shape = next(iter(domain))
                total += COST[shape] * (1 + r + 1000 * c)
    return total


def solve_part2(text: str) -> int:
    board = [line.strip() for line in text.splitlines() if line.strip()]
    height, width = len(board), len(board[0])
    if any(len(row) != width for row in board):
        raise ValueError("Board rows have different widths")
    cells = [(r, c) for r in range(height) for c in range(width) if board[r][c] != "#"]
    index = {cell: i for i, cell in enumerate(cells)}
    neighbors = [[] for _ in cells]
    for i, (r, c) in enumerate(cells):
        for dr, dc, direction, opposite in NEIGHBORS:
            j = index.get((r + dr, c + dc))
            if j is not None:
                neighbors[i].append((j, direction, opposite))

    shapes = tuple(SHAPES)
    shape_bits = {shape: 1 << i for i, shape in enumerate(shapes)}
    all_mask = (1 << len(shapes)) - 1
    dirs = {shape: SHAPES[shape] for shape in shapes}
    initial = []
    for r, c in cells:
        ch = board[r][c]
        allowed = set()
        for dr, dc, direction, _ in NEIGHBORS:
            if (r + dr, c + dc) in index:
                allowed.add(direction)
        mask = shape_bits[ch] if ch in SHAPES else all_mask
        mask = sum(
            shape_bits[shape]
            for shape in shapes
            if mask & shape_bits[shape] and dirs[shape] <= allowed
        )
        if not mask:
            raise ValueError(f"No valid trace shape at {(r, c)}")
        initial.append(mask)

    def propagate(domains):
        queue = deque(
            (i, j, direction, opposite)
            for i, links in enumerate(neighbors)
            for j, direction, opposite in links
        )
        while queue:
            i, j, direction, opposite = queue.popleft()
            domain, other = domains[i], domains[j]
            neighbor_on = sum(
                shape_bits[s] for s in shapes
                if other & shape_bits[s] and opposite in dirs[s]
            )
            neighbor_off = other & (all_mask ^ neighbor_on)
            revised = 0
            for s in shapes:
                bit = shape_bits[s]
                if domain & bit and (neighbor_on if direction in dirs[s] else neighbor_off):
                    revised |= bit
            if revised != domain:
                if not revised:
                    return False
                domains[i] = revised
                for k, kdir, opposite_k in neighbors[i]:
                    if k != j:
                        queue.append((k, i, opposite_k, kdir))

        # Edges possible in any completion must leave a connected graph.
        possible = [[] for _ in cells]
        forced = [[] for _ in cells]
        for i, links in enumerate(neighbors):
            for j, direction, opposite in links:
                if j <= i:
                    continue
                on_i = sum(shape_bits[s] for s in shapes if direction in dirs[s])
                on_j = sum(shape_bits[s] for s in shapes if opposite in dirs[s])
                can = bool(domains[i] & on_i and domains[j] & on_j) or bool(
                    domains[i] & (all_mask ^ on_i)
                    and domains[j] & (all_mask ^ on_j)
                )
                if not can:
                    continue
                possible[i].append(j)
                possible[j].append(i)
                must = all(direction in dirs[a] for a in shapes if domains[i] & shape_bits[a])
                must = must and all(opposite in dirs[b] for b in shapes if domains[j] & shape_bits[b])
                if must:
                    forced[i].append(j)
                    forced[j].append(i)

        seen = {0}
        stack = [0]
        while stack:
            i = stack.pop()
            for j in possible[i]:
                if j not in seen:
                    seen.add(j)
                    stack.append(j)
        if len(seen) != len(cells):
            return False

        # A forced closed loop cannot be joined to the remaining board.
        seen.clear()
        for start in range(len(cells)):
            if start in seen:
                continue
            component = []
            stack = [start]
            seen.add(start)
            while stack:
                i = stack.pop()
                component.append(i)
                for j in forced[i]:
                    if j not in seen:
                        seen.add(j)
                        stack.append(j)
            if len(component) < len(cells) and all(len(forced[i]) == 2 for i in component):
                return False
        return True

    def search(domains):
        if not propagate(domains):
            return None
        choices = [
            (mask.bit_count(), -sum(domains[j].bit_count() > 1 for j, _, _ in neighbors[i]), i)
            for i, mask in enumerate(domains) if mask.bit_count() > 1
        ]
        if not choices:
            return domains
        _, _, i = min(choices)
        mask = domains[i]
        while mask:
            bit = mask & -mask
            mask -= bit
            branch = domains.copy()
            branch[i] = bit
            result = search(branch)
            if result is not None:
                return result
        return None

    solution = search(initial)
    if solution is None:
        raise ValueError("No single-loop repair satisfies the board")
    total = 0
    for mask, (r, c) in zip(solution, cells):
        shape = shapes[mask.bit_length() - 1]
        total += COST[shape] * (1 + r + 1000 * c)
    return total


if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[3] / "inputs/day09/puzzle_input.txt"
    print("Part One:", solve(input_path.read_text()))
    print("Part Two:", solve_part2(input_path.read_text()))
