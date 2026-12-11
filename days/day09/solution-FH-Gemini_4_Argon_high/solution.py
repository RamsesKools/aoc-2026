from collections import deque
from pathlib import Path

# Connections: (Up, Right, Down, Left)
SHAPES = {
    "|": (1, 0, 1, 0),
    "-": (0, 1, 0, 1),
    "F": (0, 1, 1, 0),
    "7": (0, 0, 1, 1),
    "L": (1, 1, 0, 0),
    "J": (1, 0, 0, 1),
}
INV_SHAPES = {v: k for k, v in SHAPES.items()}
COSTS = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
DIRS = ((-1, 0, 0, 2), (0, 1, 1, 3), (1, 0, 2, 0), (0, -1, 3, 1))


def deduce_local(lines: list[str]) -> list[list[str]]:
    R, C = len(lines), len(lines[0])
    grid = [list(line) for line in lines]

    def can_deduce(r: int, c: int) -> str | None:
        if grid[r][c] != ".":
            return None
        req = []
        for dr, dc, _, opp in DIRS:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < R and 0 <= nc < C) or grid[nr][nc] == "#":
                req.append(0)
            elif grid[nr][nc] != ".":
                req.append(SHAPES[grid[nr][nc]][opp])
            else:
                req.append(None)
        if req.count(1) == 2:
            return INV_SHAPES[tuple(1 if x == 1 else 0 for x in req)]
        if req.count(0) == 2:
            return INV_SHAPES[tuple(0 if x == 0 else 1 for x in req)]
        return None

    q = deque()
    for r in range(R):
        for c in range(C):
            if grid[r][c] == ".":
                s = can_deduce(r, c)
                if s is not None:
                    grid[r][c] = s
                    q.append((r, c))

    while q:
        r, c = q.popleft()
        for dr, dc, _, _ in DIRS:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] == ".":
                s = can_deduce(nr, nc)
                if s is not None:
                    grid[nr][nc] = s
                    q.append((nr, nc))

    return grid


def score_grid(grid: list[list[str]]) -> int:
    total = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in COSTS:
                total += COSTS[ch] * (1 + r + 1000 * c)
    return total


def solve(grid_str: str) -> tuple[int, int]:
    lines = grid_str.strip().splitlines()
    R, C = len(lines), len(lines[0])

    grid = deduce_local(lines)
    part1 = score_grid(grid)

    total_traces = sum(1 for r in range(R) for c in range(C) if grid[r][c] != "#")
    poss: dict[tuple[int, int], set[str]] = {}
    for r in range(R):
        for c in range(C):
            ch = grid[r][c]
            if ch == "#":
                poss[(r, c)] = set()
            elif ch == ".":
                poss[(r, c)] = set(SHAPES.keys())
            else:
                poss[(r, c)] = {ch}

    def get_edge_state(r: int, c: int, d_me: int) -> int | None:
        vals = {SHAPES[s][d_me] for s in poss[(r, c)]}
        return next(iter(vals)) if len(vals) == 1 else None

    unresolved = {cell for cell, p in poss.items() if len(p) > 1}

    changed = True
    while changed and unresolved:
        changed = False
        # 1. Local edge propagation on unresolved cells and their neighbors
        q = deque(unresolved)
        in_q = set(unresolved)
        while q:
            r, c = q.popleft()
            in_q.remove((r, c))
            if not poss[(r, c)]:
                continue
            cur_p = poss[(r, c)]
            for dr, dc, d_me, d_nb in DIRS:
                nr, nc = r + dr, c + dc
                if not (0 <= nr < R and 0 <= nc < C) or not poss[(nr, nc)]:
                    allowed = {0}
                else:
                    allowed = {SHAPES[s][d_nb] for s in poss[(nr, nc)]}
                cur_p = {s for s in cur_p if SHAPES[s][d_me] in allowed}
            if cur_p != poss[(r, c)]:
                poss[(r, c)] = cur_p
                if len(cur_p) <= 1:
                    unresolved.discard((r, c))
                changed = True
                for dr, dc, _, _ in DIRS:
                    nr, nc = r + dr, c + dc
                    if (nr, nc) in unresolved and (nr, nc) not in in_q:
                        q.append((nr, nc))
                        in_q.add((nr, nc))

        if not unresolved:
            break

        # 2. Sub-loop prevention using Union-Find on forced edges
        parent = {(r, c): (r, c) for r in range(R) for c in range(C) if grid[r][c] != "#"}
        sz = {k: 1 for k in parent}

        def find(x: tuple[int, int]) -> tuple[int, int]:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a: tuple[int, int], b: tuple[int, int]) -> None:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[rb] = ra
                sz[ra] += sz[rb]

        for r in range(R):
            for c in range(C):
                if not poss[(r, c)]:
                    continue
                if c + 1 < C and poss[(r, c + 1)] and get_edge_state(r, c, 1) == 1:
                    union((r, c), (r, c + 1))
                if r + 1 < R and poss[(r + 1, c)] and get_edge_state(r, c, 2) == 1:
                    union((r, c), (r + 1, c))

        for r, c in list(unresolved):
            valid_s = set()
            for s in poss[(r, c)]:
                nbs = []
                unforced_edges = []
                for dr, dc, d_me, _ in DIRS:
                    if SHAPES[s][d_me] == 1:
                        nbs.append((r + dr, c + dc))
                        if get_edge_state(r, c, d_me) != 1:
                            unforced_edges.append((r + dr, c + dc))
                roots = {find(x) for x in ((r, c), nbs[0], nbs[1])}
                temp_p = {rt: rt for rt in roots}
                temp_sz = {rt: sz[rt] for rt in roots}

                def tfind(x: tuple[int, int]) -> tuple[int, int]:
                    while temp_p[x] != x:
                        x = temp_p[x]
                    return x

                loop_closed = False
                loop_sz = 0
                for nb in unforced_edges:
                    ra, rb = tfind(find((r, c))), tfind(find(nb))
                    if ra == rb:
                        loop_closed = True
                        loop_sz = temp_sz[ra]
                    else:
                        temp_p[rb] = ra
                        temp_sz[ra] += temp_sz[rb]
                if loop_closed and loop_sz < total_traces:
                    continue
                valid_s.add(s)

            if valid_s != poss[(r, c)]:
                poss[(r, c)] = valid_s
                if len(valid_s) <= 1:
                    unresolved.discard((r, c))
                changed = True

    final_grid = [
        ["#" if grid[r][c] == "#" else next(iter(poss[(r, c)])) for c in range(C)]
        for r in range(R)
    ]
    part2 = score_grid(final_grid)
    return part1, part2


if __name__ == "__main__":
    input_path = Path("inputs/day09/puzzle_input.txt")
    p1, p2 = solve(input_path.read_text())
    print(f"Part 1: {p1}")
    print(f"Part 2: {p2}")
