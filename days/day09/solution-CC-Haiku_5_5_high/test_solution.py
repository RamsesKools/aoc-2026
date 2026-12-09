"""Checks part one against the examples in days/day09/part1.md.

Run with: uv run python days/day09/solution-CC-Haiku_5_5_high/test_solution.py
"""

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("solution", Path(__file__).with_name("solution.py"))
solution = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(solution)


def lines(*rows: str) -> list[str]:
    return list(rows)


# Tiny board: fully given, 50104 microseconds.
TINY = lines("F-7", "|#|", "L-J")

# Larger example: partially damaged board, 290521 microseconds.
SIX = lines(
    "...#..",
    "......",
    "F...F.",
    "L..7..",
    "......",
    "...#..",
)
SIX_RESOLVED = lines(
    "F-7#F7",
    "L.....",
    "F..JF.",
    "L..7..",
    "F.....",
    "L-J#LJ",
)

# Largest example: 1853455 microseconds, every trace deducible.
TEN = lines(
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
)
TEN_RESOLVED = lines(
    "F7F-.....7",
    "|||F..|L..",
    "..||FJL-..",
    "...LJF-..J",
    "L..7#L..-7",
    "F..JF-.F7|",
    "|F7#L..|||",
    "|||F...JLJ",
    "||||..---7",
    "LJLJL----J",
)


def test_tiny() -> None:
    assert solution.total_print_time(TINY) == 50104


def test_six() -> None:
    assert solution.total_print_time(SIX) == 290521
    assert solution.render_board(SIX) == SIX_RESOLVED


def test_ten() -> None:
    assert solution.total_print_time(TEN) == 1853455
    assert solution.render_board(TEN) == TEN_RESOLVED


def render_loop(grid: list[str]) -> list[str]:
    solved = solution.solve_loop(grid)
    return ["".join(
                solution.CONNECTIONS_TRACE[frozenset(solved[(r, c)])] if (r, c) in solved else "#"
                for c in range(len(line)))
            for r, line in enumerate(grid)]


# Part two: the first example repaired into one loop, 662985 microseconds.
SIX_LOOP = lines(
    "F-7#F7",
    "L7|FJ|",
    "FJLJFJ",
    "L7F7L7",
    "FJ|L7|",
    "L-J#LJ",
)

# Part two: the larger example repaired into one loop, 2663193 microseconds.
TEN_LOOP = lines(
    "F7F-7F7F-7",
    "|||FJ||L7|",
    "||||FJL-J|",
    "|LJLJF---J",
    "L--7#L---7",
    "F--JF-7F7|",
    "|F7#L7||||",
    "|||F7|LJLJ",
    "|||||L---7",
    "LJLJL----J",
)


def test_loop_six() -> None:
    assert solution.loop_print_time(SIX) == 662985
    assert render_loop(SIX) == SIX_LOOP


def test_loop_ten() -> None:
    assert solution.loop_print_time(TEN) == 2663193
    assert render_loop(TEN) == TEN_LOOP


def test_position_factor() -> None:
    # 26 tiles tall, 3 wide, with a closed loop of traces in the bottom-right corner.
    # Factors: F 1 + 24 + 1000, 7 1 + 24 + 2000, L 1 + 25 + 1000, J 1 + 25 + 2000 (= 2026).
    grid = ["###"] * 24 + ["#F7", "#LJ"]
    expected = 5 * 1025 + 7 * 2025 + 11 * 1026 + 13 * 2026
    assert solution.total_print_time(grid) == expected == 56924


if __name__ == "__main__":
    for name, func in list(globals().items()):
        if name.startswith("test_") and callable(func):
            func()
            print(f"ok {name}")
