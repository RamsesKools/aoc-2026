from pathlib import Path

BASE_TIME = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13,
}

# Directions: N, S, E, W
DIRS = {
    "N": (-1, 0),
    "S": (1, 0),
    "E": (0, 1),
    "W": (0, -1),
}
OPP = {"N": "S", "S": "N", "E": "W", "W": "E"}

SHAPE_DIRS = {
    "|": {"N", "S"},
    "-": {"E", "W"},
    "F": {"S", "E"},
    "7": {"S", "W"},
    "L": {"N", "E"},
    "J": {"N", "W"},
}

ALL_SHAPES = set(SHAPE_DIRS.keys())


def solve_part1(grid_str: str) -> tuple[int, list[str]]:
    lines = [line.strip() for line in grid_str.strip().splitlines() if line.strip()]
    H = len(lines)
    W = len(lines[0])

    # domain[r][c] is a set of possible shapes, or None if '#'
    domain: list[list[set[str] | None]] = []
    for r in range(H):
        row: list[set[str] | None] = []
        for c in range(W):
            ch = lines[r][c]
            if ch == "#":
                row.append(None)
            elif ch == ".":
                row.append(set(ALL_SHAPES))
            else:
                row.append({ch})
        domain.append(row)

    # Propagate constraints until fixed point
    changed = True
    while changed:
        changed = False
        for r in range(H):
            for c in range(W):
                dom = domain[r][c]
                if dom is None or len(dom) == 1:
                    continue

                for d, (dr, dc) in DIRS.items():
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < H and 0 <= nc < W) or domain[nr][nc] is None:
                        can_conn = False
                        must_conn = False
                    else:
                        ndom = domain[nr][nc]
                        od = OPP[d]
                        can_conn = any(od in SHAPE_DIRS[s] for s in ndom)
                        must_conn = all(od in SHAPE_DIRS[s] for s in ndom)

                    if not can_conn:
                        new_dom = {s for s in dom if d not in SHAPE_DIRS[s]}
                        if len(new_dom) < len(dom):
                            dom = new_dom
                            domain[r][c] = dom
                            changed = True
                    elif must_conn:
                        new_dom = {s for s in dom if d in SHAPE_DIRS[s]}
                        if len(new_dom) < len(dom):
                            dom = new_dom
                            domain[r][c] = dom
                            changed = True

    total = 0
    out_lines = []
    for r in range(H):
        row_chars = []
        for c in range(W):
            dom = domain[r][c]
            if dom is None:
                row_chars.append("#")
            elif len(dom) == 1:
                ch = next(iter(dom))
                row_chars.append(ch)
                pos_factor = 1 + r + 1000 * c
                total += BASE_TIME[ch] * pos_factor
            else:
                row_chars.append(".")
        out_lines.append("".join(row_chars))

    return total, out_lines


def propagate(domain: list[list[set[str] | None]], H: int, W: int, queue: list[tuple[int, int]] | None = None) -> bool:
    from collections import deque

    if queue is None:
        q = deque((r, c) for r in range(H) for c in range(W) if domain[r][c] is not None)
    else:
        q = deque(queue)
    in_q = set(q)

    while q:
        r, c = q.popleft()
        in_q.discard((r, c))
        dom = domain[r][c]
        if dom is None:
            continue
        if len(dom) == 0:
            return False

        for d, (dr, dc) in DIRS.items():
            nr, nc = r + dr, c + dc
            if not (0 <= nr < H and 0 <= nc < W) or domain[nr][nc] is None:
                can_conn = False
                must_conn = False
            else:
                ndom = domain[nr][nc]
                od = OPP[d]
                can_conn = any(od in SHAPE_DIRS[s] for s in ndom)
                must_conn = all(od in SHAPE_DIRS[s] for s in ndom)

            if not can_conn:
                new_dom = {s for s in dom if d not in SHAPE_DIRS[s]}
            elif must_conn:
                new_dom = {s for s in dom if d in SHAPE_DIRS[s]}
            else:
                continue

            if len(new_dom) == 0:
                domain[r][c] = new_dom
                return False
            if len(new_dom) < len(dom):
                dom = new_dom
                domain[r][c] = dom
                for _, (ndr, ndc) in DIRS.items():
                    nnr, nnc = r + ndr, c + ndc
                    if 0 <= nnr < H and 0 <= nnc < W and domain[nnr][nnc] is not None:
                        if (nnr, nnc) not in in_q:
                            q.append((nnr, nnc))
                            in_q.add((nnr, nnc))
    return True


def has_premature_loop(domain: list[list[set[str] | None]], H: int, W: int, total_traces: int) -> bool:
    visited = set()
    for r in range(H):
        for c in range(W):
            dom = domain[r][c]
            if dom is None or len(dom) != 1 or (r, c) in visited:
                continue
            # Follow forced edges
            comp = []
            stack = [(r, c)]
            visited.add((r, c))
            is_closed = True
            while stack:
                cr, cc = stack.pop()
                comp.append((cr, cc))
                cdom = domain[cr][cc]
                if cdom is None or len(cdom) != 1:
                    is_closed = False
                    continue
                shape = next(iter(cdom))
                for d in SHAPE_DIRS[shape]:
                    dr, dc = DIRS[d]
                    nr, nc = cr + dr, cc + dc
                    if not (0 <= nr < H and 0 <= nc < W) or domain[nr][nc] is None:
                        return True  # invalid
                    ndom = domain[nr][nc]
                    if len(ndom) != 1:
                        is_closed = False
                    elif (nr, nc) not in visited:
                        visited.add((nr, nc))
                        stack.append((nr, nc))
            if is_closed and len(comp) < total_traces:
                return True
    return False


def solve_part2(grid_str: str) -> int:
    lines = [line.strip() for line in grid_str.strip().splitlines() if line.strip()]
    H = len(lines)
    W = len(lines[0])

    domain: list[list[set[str] | None]] = []
    total_traces = 0
    for r in range(H):
        row: list[set[str] | None] = []
        for c in range(W):
            ch = lines[r][c]
            if ch == "#":
                row.append(None)
            elif ch == ".":
                row.append(set(ALL_SHAPES))
                total_traces += 1
            else:
                row.append({ch})
                total_traces += 1
        domain.append(row)

    assert propagate(domain, H, W)

    def backtrack(dom: list[list[set[str] | None]]) -> list[list[set[str] | None]] | None:
        # Find undecided cell with smallest domain (MRV)
        best_pos = None
        best_len = 10
        for r in range(H):
            for c in range(W):
                d = dom[r][c]
                if d is not None and 1 < len(d) < best_len:
                    best_len = len(d)
                    best_pos = (r, c)
                    if best_len == 2:
                        break
            if best_len == 2:
                break

        if best_pos is None:
            if has_premature_loop(dom, H, W, total_traces):
                return None
            return dom

        r, c = best_pos
        for choice in sorted(dom[r][c]):
            new_dom = [[cell.copy() if cell is not None else None for cell in row] for row in dom]
            new_dom[r][c] = {choice}
            neighbors = [(r + dr, c + dc) for dr, dc in DIRS.values() if 0 <= r + dr < H and 0 <= c + dc < W and new_dom[r + dr][c + dc] is not None]
            if not propagate(new_dom, H, W, neighbors):
                continue
            if has_premature_loop(new_dom, H, W, total_traces):
                continue
            res = backtrack(new_dom)
            if res is not None:
                return res
        return None

    solved = backtrack(domain)
    assert solved is not None, "No solution found!"

    total = 0
    for r in range(H):
        for c in range(W):
            d = solved[r][c]
            if d is not None:
                ch = next(iter(d))
                total += BASE_TIME[ch] * (1 + r + 1000 * c)
    return total


def main() -> None:
    ex1 = """
...#..
......
F...F.
L..7..
......
...#..
"""
    t1, g1 = solve_part1(ex1)
    assert t1 == 290521, f"ex1: got {t1}, expected 290521"

    ex2 = """
F-7
|#|
L-J
"""
    t2, _ = solve_part1(ex2)
    assert t2 == 50104, f"ex2: got {t2}, expected 50104"

    ex3 = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""
    t3, g3 = solve_part1(ex3)
    assert t3 == 1853455, f"ex3: got {t3}, expected 1853455"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day09" / "puzzle_input.txt"
    puzzle_input = input_path.read_text()
    ans1, _ = solve_part1(puzzle_input)
    print(f"Part 1: {ans1}")

    p2_ex1 = solve_part2(ex1)
    assert p2_ex1 == 662985, f"p2_ex1: got {p2_ex1}, expected 662985"
    p2_ex3 = solve_part2(ex3)
    assert p2_ex3 == 2663193, f"p2_ex3: got {p2_ex3}, expected 2663193"

    ans2 = solve_part2(puzzle_input)
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
