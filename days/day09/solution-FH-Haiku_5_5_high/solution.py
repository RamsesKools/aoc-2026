"""Day 9: Peaceful Parlor - deduce damaged traces and sum print times (parts 1 and 2)."""

import sys
import threading
from pathlib import Path

UP, DOWN, LEFT, RIGHT = (-1, 0), (1, 0), (0, -1), (0, 1)
OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}

# Connections of each shape. '#' is an obstruction: it has no connections.
CONNECTIONS = {
    "|": {UP, DOWN},
    "-": {LEFT, RIGHT},
    "F": {DOWN, RIGHT},
    "7": {DOWN, LEFT},
    "L": {UP, RIGHT},
    "J": {UP, LEFT},
    "#": set(),
}
DIR_TO_SHAPE = {frozenset(v): k for k, v in CONNECTIONS.items() if k != "#"}
BASE_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
TRACES = list(BASE_TIME)


def deduce(grid: list[str]) -> dict[tuple[int, int], str]:
    """Return a map of cell -> shape for every cell whose shape is fully determined (part 1)."""
    rows, cols = len(grid), len(grid[0])
    cand: dict[tuple[int, int], set[str]] = {}
    for r in range(rows):
        for c in range(cols):
            ch = grid[r][c]
            if ch == "#":
                cand[(r, c)] = {"#"}
            elif ch == ".":
                cand[(r, c)] = set(TRACES)
            else:
                cand[(r, c)] = {ch}

    changed = True
    while changed:
        changed = False
        for (r, c), shapes in cand.items():
            keep = set()
            for s in shapes:
                ok = True
                for d in (UP, DOWN, LEFT, RIGHT):
                    nr, nc = r + d[0], c + d[1]
                    wants = d in CONNECTIONS[s]
                    if not (0 <= nr < rows and 0 <= nc < cols):
                        if wants:
                            ok = False
                            break
                        continue
                    if not any(
                        (OPPOSITE[d] in CONNECTIONS[t]) == wants for t in cand[(nr, nc)]
                    ):
                        ok = False
                        break
                if ok:
                    keep.add(s)
            if keep != shapes:
                cand[(r, c)] = keep
                changed = True

    return {pos: next(iter(s)) for pos, s in cand.items() if len(s) == 1 and "#" not in s}


def total_print_time(grid: list[str]) -> int:
    total = 0
    for (r, c), shape in deduce(grid).items():
        total += BASE_TIME[shape] * (1 + r + 1000 * c)
    return total


def build_graph(rows: int, cols: int):
    """Edges between orthogonal neighbours. Returns (ends, inc) with inc[cell] = [(edge, dir)]."""
    ends: list[tuple[int, int]] = []
    inc: list[list[tuple[int, tuple[int, int]]]] = [[] for _ in range(rows * cols)]
    for r in range(rows):
        for c in range(cols):
            a = r * cols + c
            for d in (RIGHT, DOWN):
                nr, nc = r + d[0], c + d[1]
                if nr < rows and nc < cols:
                    b = nr * cols + nc
                    e = len(ends)
                    ends.append((a, b))
                    inc[a].append((e, d))
                    inc[b].append((e, OPPOSITE[d]))
    return ends, inc


def solve_loop(grid: list[str]) -> dict[tuple[int, int], str]:
    """Find the assignment where all traces form one closed loop (part 2). Returns cell -> shape."""
    rows, cols = len(grid), len(grid[0])
    N = rows * cols
    ends, inc = build_graph(rows, cols)
    E = len(ends)
    obs = [grid[i // cols][i % cols] == "#" for i in range(N)]
    n_traces = N - sum(obs)

    fixed = dict(deduce(grid))
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] not in ".#":
                fixed[(r, c)] = grid[r][c]

    def assign(val, e, v, queue) -> bool:
        if val[e] == -1:
            val[e] = v
            queue.append(ends[e][0])
            queue.append(ends[e][1])
            return True
        return val[e] == v

    def propagate(val, queue) -> bool:
        # Every trace cell has exactly 2 connected edges; obstructions have 0.
        while queue:
            cell = queue.pop()
            if obs[cell]:
                continue
            k = u = 0
            unk = []
            for e, _ in inc[cell]:
                x = val[e]
                if x == 1:
                    k += 1
                elif x == -1:
                    u += 1
                    unk.append(e)
            if k > 2 or k + u < 2:
                return False
            if u:
                if k == 2:
                    target = 0
                elif k + u == 2:
                    target = 1
                else:
                    continue
                for e in unk:
                    if val[e] == -1:
                        val[e] = target
                        queue.append(ends[e][0])
                        queue.append(ends[e][1])
        return True

    def check(val) -> bool:
        # No closed loop may form unless it covers every trace.
        parent = list(range(N))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        open_cell = [False] * N
        for cell in range(N):
            if obs[cell]:
                continue
            for e, _ in inc[cell]:
                if val[e] == -1:
                    open_cell[cell] = True
                    break
        for e, (a, b) in enumerate(ends):
            if val[e] == 1:
                ra, rb = find(a), find(b)
                if ra != rb:
                    parent[ra] = rb
        size = [0] * N
        is_open = [False] * N
        for cell in range(N):
            if obs[cell]:
                continue
            r = find(cell)
            size[r] += 1
            if open_cell[cell]:
                is_open[r] = True
        for cell in range(N):
            if not obs[cell] and find(cell) == cell and not is_open[cell]:
                if size[cell] != n_traces:
                    return False
        return True

    def search(val):
        # Choose a branching edge: prefer extending a path end (cell with exactly one connection).
        pick = -1
        fallback = -1
        for cell in range(N):
            if obs[cell]:
                continue
            k = 0
            first = -1
            for e, _ in inc[cell]:
                if val[e] == 1:
                    k += 1
                elif val[e] == -1 and first == -1:
                    first = e
            if first == -1:
                continue
            if k == 1:
                pick = first
                break
            if fallback == -1:
                fallback = first
        if pick == -1:
            pick = fallback
        if pick == -1:
            return val if check(val) else None
        for v in (1, 0):
            trial = val[:]
            q: list[int] = []
            if assign(trial, pick, v, q) and propagate(trial, q) and check(trial):
                res = search(trial)
                if res is not None:
                    return res
        return None

    val = [-1] * E
    for e, (a, b) in enumerate(ends):
        if obs[a] or obs[b]:
            val[e] = 0
    queue: list[int] = []
    for (r, c), shape in fixed.items():
        idx = r * cols + c
        for e, d in inc[idx]:
            want = 1 if d in CONNECTIONS[shape] else 0
            if not assign(val, e, want, queue):
                raise RuntimeError("inconsistent fixed shape")
    queue.extend(range(N))
    if not propagate(val, queue) or not check(val):
        raise RuntimeError("inconsistent start")

    solution = search(val)
    if solution is None:
        raise RuntimeError("no loop found")
    result = {}
    for cell in range(N):
        if obs[cell]:
            continue
        dirs = frozenset(d for e, d in inc[cell] if solution[e] == 1)
        result[(cell // cols, cell % cols)] = DIR_TO_SHAPE[dirs]
    return result


def total_loop_time(grid: list[str]) -> int:
    total = 0
    for (r, c), shape in solve_loop(grid).items():
        total += BASE_TIME[shape] * (1 + r + 1000 * c)
    return total


EXAMPLES_1 = [
    ("F-7\n|#|\nL-J", 50104),
    ("...#..\n......\nF...F.\nL..7..\n......\n...#..", 290521),
    (
        "..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n"
        ".....-...|\n..7#L..|..\n|.........\n..||..-.-.\n..........",
        1853455,
    ),
]
EXAMPLES_2 = [
    ("F-7#F7\nL.....\nF..JF.\nL..7..\nF.....\nL-J#LJ", 662985),
    (
        "..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n"
        ".....-...|\n..7#L..|..\n|.........\n..||..-.-.\n..........",
        2663193,
    ),
]


def self_test() -> None:
    for text, expected in EXAMPLES_1:
        got = total_print_time(text.splitlines())
        assert got == expected, f"part 1 example expected {expected}, got {got}"
    print("part 1 examples ok", flush=True)
    for text, expected in EXAMPLES_2:
        got = total_loop_time(text.splitlines())
        assert got == expected, f"part 2 example expected {expected}, got {got}"
    print("part 2 examples ok", flush=True)


def main() -> None:
    self_test()
    path = Path(__file__).resolve().parents[3] / "inputs" / "day09" / "puzzle_input.txt"
    grid = path.read_text().splitlines()
    print("part 1:", total_print_time(grid), flush=True)
    print("part 2:", total_loop_time(grid), flush=True)


if __name__ == "__main__":
    sys.setrecursionlimit(1_000_000)
    threading.stack_size(512 * 1024 * 1024)
    t = threading.Thread(target=main)
    t.start()
    t.join()
