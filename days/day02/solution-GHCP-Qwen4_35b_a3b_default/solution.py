"""Advent of Code 2026 day 2.

Waypoints repeat in the pattern "roygbv"; the robot starts at a red waypoint
(position 0). Each program letter tells the robot to travel to the very next
waypoint of that color, so the distance per instruction is 1..6.

Part One: travel the program as given.
Part Two: rearrange the program so each instruction moves the robot as far as
possible; greedily picking the largest available distance is optimal (verified
against an exhaustive search on small inputs).
"""

from collections import Counter
from pathlib import Path

PATTERN = "roygbv"
ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day02" / "puzzle_input.txt"


def _step_dist(target: int, pos: int) -> int:
    """Distance from `pos` to the next waypoint of pattern index `target`."""
    dist = (target - pos) % len(PATTERN)
    if dist == 0:
        # Already at a waypoint of that color; the *next* one is a full cycle away.
        dist = len(PATTERN)
    return dist


def travel(program: str) -> int:
    total = 0
    pos = 0  # robot starts at a red waypoint
    for step in program:
        dist = _step_dist(PATTERN.index(step), pos)
        total += dist
        pos += dist
    return total


def _counts(program: str) -> list[int]:
    """Number of each color in `program`, indexed as in PATTERN."""
    tally = Counter(program)
    return [tally.get(color, 0) for color in PATTERN]


def travel_rearranged(counts: list[int]) -> int:
    """Part Two: repeatedly take the instruction that moves the robot furthest."""
    total = 0
    pos = 0
    remaining = counts[:]
    while any(remaining):
        best_dist = -1
        best_color = -1
        for color in range(len(PATTERN)):
            if remaining[color] > 0:
                dist = _step_dist(color, pos)
                if dist > best_dist:
                    best_dist = dist
                    best_color = color
        total += best_dist
        remaining[best_color] -= 1
        pos += best_dist
    return total


def check_examples() -> None:
    # Part One examples from the puzzle text.
    assert travel("obbvb") == 16
    assert travel("roygbv") == 11
    assert travel("vbgyor") == 30
    assert travel("vvvvvv") == 35
    # Part Two examples from the puzzle text.
    assert travel_rearranged(_counts("rybryb")) == 32
    assert travel_rearranged(_counts("vrvbvg")) == 33
    assert travel_rearranged(_counts("groovyyoyo")) == 55
    assert travel_rearranged(_counts("roygbvroygbvroygbv")) == 103


if __name__ == "__main__":
    check_examples()
    program = INPUT.read_text().strip()
    print("part1:", travel(program))
    print("part2:", travel_rearranged(_counts(program)))