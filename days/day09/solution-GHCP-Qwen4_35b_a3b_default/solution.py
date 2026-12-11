"""Advent of Code 2026 Day 9: Peaceful Parlor - Part One.

Deduce damaged traces on the mainboard by constraint propagation, then
sum print times (base time * position factor) of all known traces.

Usage: uv run python solution.py [input-file]
"""

import sys
from pathlib import Path

# Shape -> directions it connects to
SHAPES = {
    "|": {"U", "D"},
    "-": {"L", "R"},
    "F": {"D", "R"},
    "7": {"D", "L"},
    "L": {"U", "R"},
    "J": {"U", "L"},
}
BASE_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
OPPOSITE = {"U": "D", "D": "U", "L": "R", "R": "L"}
DELTA = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def deduce(grid):
    """Propagate constraints until fixpoint.

    Returns a copy of the grid where every damaged trace whose shape is
    forced has been replaced; undecidable '.' tiles stay '.'.
    """
    h, w = len(grid), len(grid[0])
    # possible[r][c]: candidate shapes for a damaged tile; None for tiles
    # that are already known ('#' or a fixed trace shape).
    possible = [[None] * w for _ in range(h)]
    for r in range(h):
        for c in range(w):
            t = grid[r][c]
            if t == ".":
                possible[r][c] = set(SHAPES)
            elif t in SHAPES:
                possible[r][c] = {t}

    def known(r, c):
        """Shape char if the tile is known (fixed or resolved), else '.'."""
        t = grid[r][c]
        if t != ".":
            return t
        p = possible[r][c]
        return next(iter(p)) if len(p) == 1 else "."

    changed = True
    while changed:
        changed = False
        for r in range(h):
            for c in range(w):
                poss = possible[r][c]
                if poss is None or len(poss) == 1:
                    continue
                new = set()
                for s in poss:
                    dirs = SHAPES[s]
                    ok = True
                    # Every connection of the shape must be legal...
                    for d in dirs:
                        nr, nc = r + DELTA[d][0], c + DELTA[d][1]
                        if not (0 <= nr < h and 0 <= nc < w):
                            ok = False  # ...on-board...
                            break
                        nt = known(nr, nc)
                        if nt == "#":
                            ok = False  # ...not into an obstruction...
                            break
                        if nt != "." and OPPOSITE[d] not in SHAPES[nt]:
                            ok = False  # ...and the known neighbor connects back
                            break
                    if ok:
                        # ...and a known neighbor that connects toward us
                        # forces the tile to connect back toward it.
                        for d2 in ("U", "D", "L", "R"):
                            nr, nc = r + DELTA[d2][0], c + DELTA[d2][1]
                            if 0 <= nr < h and 0 <= nc < w:
                                nt = known(nr, nc)
                                if (nt in SHAPES
                                        and OPPOSITE[d2] in SHAPES[nt]
                                        and d2 not in dirs):
                                    ok = False
                                    break
                    if ok:
                        new.add(s)
                if len(new) != len(poss):
                    possible[r][c] = new
                    changed = True

    result = [row[:] for row in grid]
    for r in range(h):
        for c in range(w):
            p = possible[r][c]
            if p is not None and len(p) == 1:
                result[r][c] = next(iter(p))
    return result


def print_time(grid):
    total = 0
    for r, row in enumerate(grid):
        for c, tile in enumerate(row):
            if tile in BASE_TIME:
                total += BASE_TIME[tile] * (1 + r + 1000 * c)
    return total


def solve(text):
    lines = [line for line in text.splitlines() if line.strip()]
    deduced = deduce([list(line) for line in lines])
    return print_time(deduced), deduced


def main():
    text = Path(sys.argv[1]).read_text() if len(sys.argv) > 1 else sys.stdin.read()
    total, deduced = solve(text)
    print("\n".join("".join(row) for row in deduced))
    print(total)


if __name__ == "__main__":
    main()