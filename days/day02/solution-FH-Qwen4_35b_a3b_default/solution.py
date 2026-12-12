"""Advent of Code 2026, Day 2: Fulminating Farmland.

The robot travels an endless repeating row of waypoints
    r o y g b v  (indices 0..5)
and starts on a red waypoint. Each program instruction names the color of
the very next waypoint it may go to, so the robot moves forward by the
smallest positive distance that reaches a waypoint of that color.

Part One: follow the given program, summing the distances.

Part Two: rearrange the program's instructions (colors only) so that every
time the robot is about to move, the instruction it uses would cause it to
move as far as possible. Distances 1..6 from any position map to distinct
colors, so the greedy choice is unique and deterministic.

Usage:
    uv run python days/day02/solution-FH-Qwen4_35b_a3b_default/solution.py
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path

COLORS = "roygbv"
INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"


def travel_distance(program: str) -> int:
    """Part One: total distance the robot travels for `program`."""
    current = COLORS.index("r")  # 0, the red waypoint
    total = 0
    for instruction in program:
        target = COLORS.index(instruction)
        step = (target - current) % len(COLORS)
        if step == 0:
            # Same color again: the robot must travel on to the *next*
            # waypoint of that color, a full cycle away.
            step = len(COLORS)
        total += step
        current = (current + step) % len(COLORS)
    return total


def farthest_distance(program: str) -> int:
    """Part Two: total distance after rearranging for maximal moves."""
    counts = Counter(program)
    current = COLORS.index("r")
    total = 0
    while sum(counts.values()) > 0:
        # Distance from the current waypoint to each remaining color.
        # All six distances 1..6 are distinct, so the best is unique.
        step, color = max(
            ((t - current) % len(COLORS) or len(COLORS), c)
            for c, t in ((c, COLORS.index(c)) for c in counts)
            if counts[c] > 0
        )
        counts[color] -= 1
        total += step
        current = (current + step) % len(COLORS)
    return total


def main() -> None:
    examples_one = {"obbvb": 16, "roygbv": 11, "vbgyor": 30, "vvvvvv": 35}
    for program, expected in examples_one.items():
        got = travel_distance(program)
        assert got == expected, f"part 1 example {program!r}: got {got}, want {expected}"

    examples_two = {
        "rybryb": 32,
        "vrvbvg": 33,
        "groovyyoyo": 55,
        "roygbvroygbvroygbv": 103,
    }
    for program, expected in examples_two.items():
        got = farthest_distance(program)
        assert got == expected, f"part 2 example {program!r}: got {got}, want {expected}"
    print("examples: ok")

    program = INPUT_PATH.read_text().strip()
    print(f"program length: {len(program)}")
    print(f"part one answer: {travel_distance(program)}")
    print(f"part two answer: {farthest_distance(program)}")


if __name__ == "__main__":
    main()
