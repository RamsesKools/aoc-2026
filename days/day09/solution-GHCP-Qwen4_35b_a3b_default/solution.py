#!/usr/bin/env python3
"""Advent of Code 2026 Day 9: Peaceful Parlor.

Deduce the shapes of damaged traces on a mainboard and estimate the print
time of the partially-repaired board.

Run the examples as tests with ``--test``; otherwise the puzzle input is
solved and the Part One answer is printed.
"""

from __future__ import annotations

import sys
from pathlib import Path

# The two directions each trace shape connects to.
SHAPES = {
    "|": ("U", "D"),
    "-": ("L", "R"),
    "F": ("D", "R"),
    "7": ("D", "L"),
    "L": ("U", "R"),
    "J": ("U", "L"),
}

# Base print time in microseconds for each trace shape.
BASE_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

STEP = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
OPPOSITE = {"U": "D", "D": "U", "L": "R", "R": "L"}


def deduce(rows: list[str]) -> list[list[str]]:
    """Return the board with every deducible damaged trace resolved.

    A trace connects in exactly two directions and connections are mutual:
    tile A points at tile B if and only if B points back at A. A trace can
    never point off the board or into an obstruction (``#``). A damaged
    trace (``.``) is fixed once a single shape satisfies all of these
    local constraints; the rules are applied repeatedly to a fixpoint.
    """
    height, width = len(rows), len(rows[0])
    board = [list(row) for row in rows]

    def candidate_shapes(r: int, c: int) -> set[str]:
        candidates: set[str] = set()
        for shape, directions in SHAPES.items():
            # Neither connection may leave the board or hit an obstruction.
            if any(
                not (0 <= r + dr < height and 0 <= c + dc < width)
                or board[r + dr][c + dc] == "#"
                for dr, dc in (STEP[d] for d in directions)
            ):
                continue
            # Connections with known neighbours must be mutual: this shape
            # points toward a neighbour exactly when that neighbour points
            # back at this tile.
            if any(
                (neighbor := board[r + dr][c + dc]) not in (".", "#")
                and ((d in directions) != (OPPOSITE[d] in SHAPES[neighbor]))
                for d, (dr, dc) in STEP.items()
                if 0 <= r + dr < height and 0 <= c + dc < width
            ):
                continue
            candidates.add(shape)
        return candidates

    changed = True
    while changed:
        changed = False
        for r in range(height):
            for c in range(width):
                if board[r][c] != ".":
                    continue
                candidates = candidate_shapes(r, c)
                if len(candidates) == 1:
                    board[r][c] = candidates.pop()
                    changed = True
    return board


def print_time(board: list[list[str]]) -> int:
    """Total microseconds to print every trace on the board.

    Each tile's base time is multiplied by its position factor:
    ``1 + row + 1000 * column``.
    """
    total = 0
    for r, row in enumerate(board):
        for c, tile in enumerate(row):
            if tile in BASE_TIME:
                total += BASE_TIME[tile] * (1 + r + 1000 * c)
    return total


def run_tests() -> None:
    example_1 = [
        "...#..",
        "......",
        "F...F.",
        "L..7..",
        "......",
        "...#..",
    ]
    assert print_time(deduce(example_1)) == 290521

    tiny = ["F-7", "|#|", "L-J"]
    assert print_time([list(row) for row in tiny]) == 50104

    example_2 = [
        "..........",
        ".|.F..|...",
        "..|....-..",
        "...L.F-..J",
        "L...#...-.",
        ".....-...|",
        "..7#L..|..",
        "|.........",
        "..||..-.-.",
        "..........",
    ]
    assert print_time(deduce(example_2)) == 1853455

    print("all example tests passed")


def main() -> None:
    if "--test" in sys.argv:
        run_tests()
        return

    root = Path(__file__).resolve().parents[3]
    input_path = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else root / "inputs" / "day09" / "puzzle_input.txt"
    )
    rows = input_path.read_text().splitlines()
    print(print_time(deduce(rows)))


if __name__ == "__main__":
    main()