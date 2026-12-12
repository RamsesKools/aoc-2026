"""Tests: the hierarchical solver against brute-force BFS on fully built maps."""

import importlib.util
import re
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("solution", HERE / "solution.py")
sol = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sol)

EXAMPLE = (HERE / "example.txt").read_text()
PUZZLE = (HERE / "../part1.md").resolve().read_text()
INPUT = HERE.parents[2] / "inputs" / "day12" / "puzzle_input.txt"


def expand(rooms, start, expansions):
    names = rooms[start][0]
    for _ in range(expansions):
        k = len(rooms[start][0])
        names = ["".join(rooms[names[r // k][c // k]][0][r % k][c % k] for c in range(len(names) * k))
                 for r in range(len(names) * k)]
    return names


def mundane(rooms, names):
    n = len(rooms[names[0][0]][1])
    return ["".join(rooms[names[r // n][c // n]][1][r % n][c % n] for c in range(len(names) * n))
            for r in range(len(names) * n)]


def brute(grid, src_side="W", dst_side="E"):
    size = len(grid)
    cells = {
        "W": [(r, 0) for r in range(size)],
        "E": [(r, size - 1) for r in range(size)],
        "N": [(0, c) for c in range(size)],
        "S": [(size - 1, c) for c in range(size)],
    }
    src = [p for p in cells[src_side] if grid[p[0]][p[1]] == "."]
    dst = {p for p in cells[dst_side] if grid[p[0]][p[1]] == "."}
    dist = {p: 0 for p in src}
    q = deque(src)
    while q:
        p = q.popleft()
        if p in dst:
            return dist[p]
        r, c = p
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] == "." and (nr, nc) not in dist:
                dist[(nr, nc)] = dist[p] + 1
                q.append((nr, nc))
    return None


def text_blocks():
    return re.findall(r"```text\n(.*?)```", PUZZLE, re.S)


def test_example_maps_render():
    rooms = sol.parse(EXAMPLE)
    blocks = text_blocks()
    shown_25 = blocks[1].split("\n")[:25]
    assert mundane(rooms, expand(rooms, "T", 0)) == shown_25
    shown_names = blocks[4].split("\n")[:25]
    assert expand(rooms, "T", 1) == shown_names
    corner = [line[:70] for line in blocks[5].split("\n")[:25]]
    full = mundane(rooms, expand(rooms, "T", 1))
    assert [row[:70] for row in full[:25]] == corner


def test_example_small():
    assert sol.solve(EXAMPLE, expansions=0) == 40
    rooms = sol.parse(EXAMPLE)
    assert brute(mundane(rooms, expand(rooms, "T", 0))) == 40


def test_example_brute_levels():
    rooms = sol.parse(EXAMPLE)
    for e in range(4):
        grid = mundane(rooms, expand(rooms, "T", e))
        assert sol.solve(EXAMPLE, expansions=e) == brute(grid), e


def test_example_full():
    assert sol.solve(EXAMPLE) == 19472200


def test_input_level1_all_rooms_all_sides():
    if not INPUT.exists():
        return
    text = INPUT.read_text()
    rooms = sol.parse(text)
    mats = sol.macro_matrices(rooms, 1)
    for name in rooms:
        grid = mundane(rooms, expand(rooms, name, 0))
        for a in sol.DIRS:
            for b in sol.DIRS:
                if a < b:
                    want = brute(grid, a, b)
                    got = mats[name][sol.DIRS.index(a)][sol.DIRS.index(b)]
                    assert got == want, (name, a, b, got, want)


if __name__ == "__main__":
    for fn_name, fn in list(globals().items()):
        if fn_name.startswith("test_"):
            fn()
            print("ok", fn_name)
